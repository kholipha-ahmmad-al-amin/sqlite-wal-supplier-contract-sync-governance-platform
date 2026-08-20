from flask import Flask,jsonify,request
from .store import ContractStore,ContractError
app=Flask(__name__);store=ContractStore('/tmp/supplier-contracts.db')
def call(fn):
 try:return jsonify(fn())
 except ContractError as e:return jsonify({'code':e.code,'message':str(e)}),{'FORBIDDEN':403,'VALIDATION':400,'CONFLICT':409,'NOT_FOUND':404}[e.code]
@app.post('/contracts')
def create():
 body=request.get_json(force=True);return call(lambda:store.create(request.headers.get('X-Role'),body.get('contract_id',''),body.get('supplier_id','')))
@app.post('/contracts/<id>/sync')
def sync(id):
 body=request.get_json(force=True);return call(lambda:store.sync(request.headers.get('X-Role'),id,body.get('upstream_version',0)))
@app.post('/contracts/<id>/approve')
def approve(id):return call(lambda:store.approve(request.headers.get('X-Role'),id))
if __name__=='__main__':app.run(host='0.0.0.0',port=14700)
