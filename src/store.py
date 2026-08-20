import sqlite3
from datetime import UTC,datetime
class ContractError(Exception):
 def __init__(self,code,message):super().__init__(message);self.code=code
class ContractStore:
 def __init__(self,path=':memory:'):
  self.db=sqlite3.connect(path,check_same_thread=False);self.db.row_factory=sqlite3.Row;self.db.execute('PRAGMA journal_mode=WAL');self.db.execute('PRAGMA foreign_keys=ON')
  self.db.executescript('CREATE TABLE IF NOT EXISTS contracts(contract_id TEXT PRIMARY KEY,supplier_id TEXT NOT NULL,version INTEGER NOT NULL,state TEXT NOT NULL);CREATE TABLE IF NOT EXISTS contract_audits(id INTEGER PRIMARY KEY,contract_id TEXT NOT NULL,action TEXT NOT NULL,role TEXT NOT NULL,occurred_at TEXT NOT NULL,FOREIGN KEY(contract_id) REFERENCES contracts(contract_id));')
 def _audit(self,id,action,role):self.db.execute('INSERT INTO contract_audits(contract_id,action,role,occurred_at) VALUES(?,?,?,?)',(id,action,role,datetime.now(UTC).isoformat()));self.db.commit()
 def _get(self,id):
  row=self.db.execute('SELECT * FROM contracts WHERE contract_id=?',(id,)).fetchone()
  if not row:raise ContractError('NOT_FOUND','contract was not found')
  return dict(row)
 def create(self,role,id,supplier):
  if role!='contract-clerk':raise ContractError('FORBIDDEN','contract-clerk role is required')
  if not id.startswith('CTR-') or not supplier.startswith('SUP-'):raise ContractError('VALIDATION','valid contract and supplier identifiers are required')
  if self.db.execute('SELECT 1 FROM contracts WHERE contract_id=?',(id,)).fetchone():raise ContractError('CONFLICT','contract already exists')
  self.db.execute('INSERT INTO contracts VALUES(?,?,?,?)',(id,supplier,1,'draft'));self._audit(id,'contract.created',role);return self._get(id)
 def sync(self,role,id,upstream_version):
  if role!='integration-governor':raise ContractError('FORBIDDEN','integration-governor role is required')
  item=self._get(id)
  if upstream_version<=item['version']:raise ContractError('CONFLICT','upstream version must advance local version')
  if item['state']=='approved':raise ContractError('CONFLICT','approved contract cannot be synchronized')
  self.db.execute('UPDATE contracts SET version=?,state=? WHERE contract_id=?',(upstream_version,'synced',id));self._audit(id,'contract.synchronized',role);return self._get(id)
 def approve(self,role,id):
  if role!='contract-manager':raise ContractError('FORBIDDEN','contract-manager role is required')
  item=self._get(id)
  if item['state']!='synced':raise ContractError('CONFLICT','only synchronized contract can be approved')
  self.db.execute("UPDATE contracts SET state='approved' WHERE contract_id=?",(id,));self._audit(id,'contract.approved',role);return self._get(id)
 def journal_mode(self):return self.db.execute('PRAGMA journal_mode').fetchone()[0]
