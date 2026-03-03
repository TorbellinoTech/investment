"""
Comprehensive Test Suite for Blockchain Consensus Implementation
"""

import unittest
import sys
from datetime import datetime

# Import blockchain components
sys.path.insert(0, '/home/claude/torbellino-solution')
from blockchain_consensus import (
    Blockchain, Block, Transaction, ConsensusType,
    ProofOfWork, ProofOfStake
)


class TestTransaction(unittest.TestCase):
    """Test Transaction class"""
    
    def setUp(self):
        self.transaction = Transaction(
            timestamp=datetime.now().isoformat(),
            trader_id="trader_test",
            asset="TEST",
            quantity=100,
            price=50.00,
            tx_type="buy"
        )
    
    def test_transaction_creation(self):
        self.assertEqual(self.transaction.trader_id, "trader_test")
        self.assertEqual(self.transaction.quantity, 100)
        self.assertEqual(self.transaction.price, 50.00)
    
    def test_transaction_hash(self):
        hash1 = self.transaction.hash()
        self.assertEqual(len(hash1), 64)


class TestBlock(unittest.TestCase):
    """Test Block class"""
    
    def setUp(self):
        self.transaction = Transaction(
            timestamp=datetime.now().isoformat(),
            trader_id="trader_test",
            asset="TEST",
            quantity=100,
            price=50.00,
            tx_type="buy"
        )
        
        self.block = Block(
            index=0,
            timestamp=datetime.now().isoformat(),
            transactions=[self.transaction],
            previous_hash="0" * 64,
            miner_id="test_miner"
        )
    
    def test_block_creation(self):
        self.assertEqual(self.block.index, 0)
        self.assertEqual(len(self.block.transactions), 1)
    
    def test_block_hash(self):
        hash1 = self.block.hash()
        self.assertEqual(len(hash1), 64)
        self.block.nonce += 1
        hash2 = self.block.hash()
        self.assertNotEqual(hash1, hash2)


class TestProofOfWork(unittest.TestCase):
    """Test PoW consensus"""
    
    def setUp(self):
        self.pow = ProofOfWork(difficulty=2)
    
    def test_mine_block(self):
        block = Block(
            index=0,
            timestamp=datetime.now().isoformat(),
            transactions=[],
            previous_hash="0" * 64
        )
        
        mined = self.pow.mine_block(block)
        self.assertGreater(mined.nonce, 0)
        self.assertTrue(mined.hash().startswith("00"))


class TestBlockchain(unittest.TestCase):
    """Test Blockchain class"""
    
    def setUp(self):
        self.blockchain = Blockchain(ConsensusType.PROOF_OF_WORK, difficulty=2)
    
    def test_genesis_block(self):
        self.assertEqual(len(self.blockchain.chain), 1)
        self.assertEqual(self.blockchain.chain[0].index, 0)
    
    def test_add_transaction(self):
        tx = Transaction(
            timestamp=datetime.now().isoformat(),
            trader_id="trader_1",
            asset="TEST",
            quantity=100,
            price=50.0,
            tx_type="buy"
        )
        
        result = self.blockchain.add_transaction(tx)
        self.assertTrue(result)
    
    def test_mine_block(self):
        tx = Transaction(
            timestamp=datetime.now().isoformat(),
            trader_id="trader_1",
            asset="TEST",
            quantity=100,
            price=50.0,
            tx_type="buy"
        )
        
        self.blockchain.add_transaction(tx)
        block = self.blockchain.mine_block("miner_1")
        
        self.assertIsNotNone(block)
        self.assertEqual(len(self.blockchain.chain), 2)
    
    def test_chain_validation(self):
        for i in range(3):
            tx = Transaction(
                timestamp=datetime.now().isoformat(),
                trader_id=f"trader_{i}",
                asset="TEST",
                quantity=100,
                price=50.0,
                tx_type="buy"
            )
            self.blockchain.add_transaction(tx)
            self.blockchain.mine_block(f"miner_{i}")
        
        self.assertTrue(self.blockchain.validate_chain())
    
    def test_get_balance(self):
        tx = Transaction(
            timestamp=datetime.now().isoformat(),
            trader_id="trader_1",
            asset="APPL",
            quantity=100,
            price=150.0,
            tx_type="buy"
        )
        
        self.blockchain.add_transaction(tx)
        self.blockchain.mine_block("miner_1")
        
        balance = self.blockchain.get_balance("trader_1")
        self.assertEqual(balance["APPL"], 100)


if __name__ == "__main__":
    unittest.main(verbosity=2)