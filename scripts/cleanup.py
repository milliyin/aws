from builder.deploy import cleanup
import sys
cleanup(sys.argv[1] if len(sys.argv)>1 else "serverless-crud")
