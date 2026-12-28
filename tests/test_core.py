import json,subprocess,sys,tempfile,threading,time,unittest,urllib.error,urllib.request,zipfile
from pathlib import Path
from builder.generate import ROOT,export_project,generate
from builder.validate import ConfigError,load,validate

class CoreTests(unittest.TestCase):
 def cfg(self): return json.loads((ROOT/"presets"/"serverless-crud.json").read_text())
 def tearDown(self):
  import shutil
  for name in ("test-clean","test-booking","test-express"): shutil.rmtree(ROOT/"output"/name,ignore_errors=True);(ROOT/"output"/(name+".zip")).unlink(missing_ok=True)
 def test_validation_and_dependencies(self):
  for module in ("search","billing","analytics","export","files"):
   c=self.cfg();c["modules"]=[module]
   with self.assertRaisesRegex(ConfigError,"unsupported module "+module):validate(c)
 def test_unsafe_name_and_lambda_memory_rejected(self):
  c=self.cfg();c["name"]="../../bad"
  with self.assertRaises(ConfigError):validate(c)
  c=self.cfg();c["database"]="memory"
  with self.assertRaisesRegex(ConfigError,"not persistent"):validate(c)
 def test_clean_regeneration_excludes_modules(self):
  c=json.loads((ROOT/"presets"/"guest-house.json").read_text());c["name"]="test-clean";p=generate(c)
  self.assertIn("booking",(p/"project.json").read_text())
  c=self.cfg();c["name"]="test-clean";p=generate(c,overwrite=True);alltext="\n".join(x.read_text(errors="ignore") for x in p.rglob("*") if x.is_file())
  self.assertNotIn('"booking"',alltext);self.assertNotIn("/availability",alltext);self.assertNotIn("NIGHTS_TABLE",alltext)
 def test_booking_selective_resources(self):
  c=json.loads((ROOT/"presets"/"guest-house.json").read_text());c["name"]="test-booking";p=generate(c)
  app=(p/"backend"/"app.py").read_text();infra=(p/"infrastructure"/"template.yml").read_text()
  self.assertIn("transact_write_items",app);self.assertIn("/availability",app);self.assertIn("Nights:",infra);compile(app,"app.py","exec")
  self.assertIn("AWS::ApiGateway::RestApi",infra);self.assertIn('post',infra);self.assertIn('/cancel',infra);self.assertIn("ApiUrl:",infra)
  self.assertNotIn("AWS::ApiGatewayV2::Api",infra);self.assertNotIn('/order',infra)
 def test_http_api_has_only_crud_routes(self):
  c=self.cfg();c["name"]="test-clean";p=generate(c);infra=(p/"infrastructure"/"template.yml").read_text();readme=(p/"README.md").read_text()
  self.assertIn("AWS::ApiGatewayV2::Api",infra);self.assertIn("AWS::ApiGatewayV2::Integration",infra);self.assertIn("AWS::Lambda::Permission",infra);self.assertIn("StageName: '$default'",infra);self.assertIn("ApiUrl:",infra)
  for route in ("GET /items","POST /items","GET /items/{id}","PUT /items/{id}","DELETE /items/{id}"): self.assertIn(route,infra)
  for absent in ("/availability","/cancel","/order","Nights:"): self.assertNotIn(absent,infra)
  self.assertIn("API Gateway http API",readme);self.assertNotIn("creates no public API",readme)
  app=(p/"backend"/"app.py").read_text();self.assertNotIn(":true",app);self.assertNotIn(":false",app);compile(app,"app.py","exec")
  page=(p/"frontend"/"index.html").read_text();self.assertRegex(page,r'script\.js\?v=[0-9a-f]{12}');self.assertRegex(page,r'config\.js\?v=[0-9a-f]{12}')
 def test_express_is_honest_memory_runtime(self):
  c=json.loads((ROOT/"presets"/"todo-express.json").read_text());c["name"]="test-express";p=generate(c)
  app=(p/"backend"/"app.js").read_text();infra=(p/"infrastructure"/"template.yml").read_text()
  self.assertIn("DynamoDBDocumentClient",app);self.assertIn("ScanCommand",app);self.assertIn('app.use(cors())',app);self.assertNotIn("new Map",app)
  for text in ("AWS::EC2::VPC","AWS::EC2::Subnet","AWS::EC2::InternetGateway","AWS::EC2::EIP","AWS::IAM::InstanceProfile","AWS::DynamoDB::Table","DeletionProtectionEnabled: true","AWS::S3::Bucket","WebsiteConfiguration","s3:GetObject","dynamodb:Scan","current.zip","labapp-update.service","Requires=labapp-update.service","node --check app.js","ln -sfn","useradd --system","User=labapp","chown -R labapp:labapp","install -d -m 0750 -o root -g labapp /opt/labapp","RemainAfterExit=yes","Update failed; keeping the previous validated release","trap fallback ERR","DeploymentAz: {Type: AWS::EC2::AvailabilityZone::Name}","SetDeploymentAz:","UseDeploymentAz: !Equals","AvailabilityZone: !If [UseDeploymentAz, !Ref DeploymentAz, !Ref 'AWS::NoValue']","AmazonSSMManagedInstanceCore"):
   self.assertIn(text,infra)
  lines=infra.splitlines();start=lines.index("        Fn::Base64: !Sub |")+1;end=next(i for i in range(start,len(lines)) if lines[i].startswith("  ElasticIp:"))
  self.assertTrue(all(not line.strip() or line.startswith("          ") for line in lines[start:end]))
  self.assertNotIn("s3:ListBucket",infra);self.assertNotIn("dynamodb:*",infra);self.assertNotIn("ec2:*",infra);self.assertNotIn("AWS_ACCESS_KEY",infra)
 def test_express_requires_persistent_workflow(self):
  c=json.loads((ROOT/"presets"/"todo-express.json").read_text());c["database"]="memory"
  with self.assertRaisesRegex(ConfigError,"persistent DynamoDB"):validate(c)
 def test_ec2_scripts_dry_run_without_aws_mutation(self):
  for script in ("ec2.sh","scripts/ec2-setup.sh"):
   r=subprocess.run(["bash",script,"presets/todo-express.json","--dry-run"],cwd=ROOT,capture_output=True,text=True)
   self.assertEqual(r.returncode,0,r.stderr);self.assertIn("NO AWS MUTATIONS",r.stdout);self.assertNotIn("aws s3 cp",r.stdout)
  setup=(ROOT/"scripts"/"ec2-setup.sh").read_text();self.assertIn("describe-stack-resource",setup);self.assertIn("describe-subnets",setup)
  update=(ROOT/"ec2.sh").read_text();self.assertIn('no-cache, no-store, must-revalidate',update)
 def test_cloudshell_wizard_without_editor(self):
  target=ROOT/"config"/"ec2-exam.json"
  answers="\n".join(("ec2","Student App","students","id","Student ID","showtime","y","name","Student Name","text","y","n"))+"\n"
  try:
   r=subprocess.run([sys.executable,"wizard.py"],cwd=ROOT,input=answers,capture_output=True,text=True,timeout=10)
   self.assertEqual(r.returncode,0,r.stderr);self.assertIn("Enter only y or n.",r.stdout);self.assertIn("./ec2.sh config/ec2-exam.json",r.stdout)
   cfg=json.loads(target.read_text());self.assertEqual(cfg["resource"],"students");self.assertEqual(cfg["fields"][1]["key"],"name")
  finally: target.unlink(missing_ok=True)
 def test_exam_script_prints_absolute_download_path(self):
  script=(ROOT/"exam.sh").read_text()
  self.assertIn('realpath "output/$PROJECT/$PROJECT-frontend.zip"',script)
  self.assertIn("CloudShell Actions > Download file",script)
 def test_standalone_zip_safe(self):
  c=self.cfg();c["name"]="test-clean";p=generate(c);z=export_project(p)
  with zipfile.ZipFile(z) as f:
   names=f.namelist();self.assertIn("backend/app.py",names);self.assertNotIn("builder/generate.py",names);self.assertTrue(all(".." not in x and not x.startswith("/") for x in names))
 def test_local_demo_contract(self):
  c=self.cfg();c["name"]="test-clean";p=generate(c);proc=subprocess.Popen([sys.executable,"local_demo.py"],cwd=p,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  try:
   base="http://127.0.0.1:8080/items"
   for _ in range(30):
    try: urllib.request.urlopen(base,timeout=.2);break
    except urllib.error.URLError: time.sleep(.1)
   else: self.fail("local demo did not become ready within 3 seconds")
   req=urllib.request.Request(base,data=b'{"id":"1","name":"A","price":2}',headers={"content-type":"application/json"},method="POST")
   self.assertEqual(urllib.request.urlopen(req,timeout=3).status,201);self.assertEqual(len(json.load(urllib.request.urlopen(base,timeout=3))["items"]),1)
   with self.assertRaises(urllib.error.HTTPError):urllib.request.urlopen(urllib.request.Request(base,data=b'bad',method="POST"),timeout=3)
  finally: proc.terminate();proc.wait(timeout=3)
 def test_plan_has_no_mutation(self):
  c=self.cfg();c["name"]="test-clean";generate(c);r=subprocess.run([sys.executable,"-m","builder.deploy","plan","test-clean"],cwd=ROOT,capture_output=True,text=True)
  self.assertEqual(r.returncode,0);self.assertIn("NO AWS MUTATIONS",r.stdout)
 def test_master_packaging_excludes_archives_and_caches(self):
  from scripts.package_master import package
  target=ROOT.parent/"test-master-package.zip"
  try:
   package(target)
   with zipfile.ZipFile(target) as archive:
    names=archive.namelist();self.assertIn("AWS-Lab-Kit/README.md",names);self.assertFalse(any("__pycache__" in x or x.endswith(".zip") for x in names))
    self.assertTrue(all(name.startswith("AWS-Lab-Kit/") for name in names))
  finally: target.unlink(missing_ok=True)
if __name__=="__main__":unittest.main()
