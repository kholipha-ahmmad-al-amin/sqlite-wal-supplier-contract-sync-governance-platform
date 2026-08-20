import os,tempfile,unittest
from src.store import ContractError,ContractStore
class ContractStoreTests(unittest.TestCase):
 def test_wal_create_sync_and_approve_lifecycle(self):
  file=tempfile.NamedTemporaryFile(delete=False);file.close();app=ContractStore(file.name);self.assertEqual(app.journal_mode().lower(),'wal');app.create('contract-clerk','CTR-254','SUP-254');self.assertEqual(app.sync('integration-governor','CTR-254',2)['state'],'synced');self.assertEqual(app.approve('contract-manager','CTR-254')['state'],'approved');os.unlink(file.name)
 def test_authorization_validation_conflict_and_missing_controls(self):
  app=ContractStore();
  with self.assertRaises(ContractError):app.create('supplier-owner','CTR-254','SUP-254')
  with self.assertRaises(ContractError):app.create('contract-clerk','bad','bad')
  app.create('contract-clerk','CTR-254','SUP-254')
  with self.assertRaises(ContractError):app.create('contract-clerk','CTR-254','SUP-254')
  with self.assertRaises(ContractError):app.sync('integration-governor','CTR-254',1)
  with self.assertRaises(ContractError):app.approve('contract-manager','CTR-254')
  with self.assertRaises(ContractError):app.sync('integration-governor','CTR-none',2)
 def test_approved_contract_cannot_be_resynchronized(self):
  app=ContractStore();app.create('contract-clerk','CTR-255','SUP-254');app.sync('integration-governor','CTR-255',2);app.approve('contract-manager','CTR-255')
  with self.assertRaises(ContractError):app.sync('integration-governor','CTR-255',3)

