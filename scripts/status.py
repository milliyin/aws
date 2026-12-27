from builder.deploy import status
import sys
status(sys.argv[1] if len(sys.argv)>1 else "serverless-crud")
