"""
Blockchain Consensus Implementation for Investment Platform
Implements distributed consensus mechanisms for trade settlement and verification.
Based on concepts from "Distributed Consensus" (distributedconsensus.net)
"""

import hashlib
import json
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional, Set
from datetime import datetime
from enum import Enum
import time


class ConsensusType(Enum):
    """Types of consensus mechanisms"""
    PROOF_OF_WORK = "pow"
    PROOF_OF_STAKE = "pos"
    PBFT = "pbft"  # Practical Byzantine Fault Tolerant


@dataclass
class Transaction:
    """Represents a market trade transaction"""
    timestamp: str
    trader_id: str
    asset: str
    quantity: float
    price: float
    tx_type: str  # "buy" or "sell"
    nonce: int = 0
    
    def to_dict(self) -> dict:
        return asdict(self)
    
    def hash(self) -> str:
        """Generate SHA-256 hash of transaction"""
        tx_string = json.dumps(self.to_dict(), sort_keys=True)
        return hashlib.sha256(tx_string.encode()).hexdigest()


@dataclass
class Block:
    """Represents a block in the blockchain"""
    index: int
    timestamp: str
    transactions: List[Transaction]
    previous_hash: str
    nonce: int = 0
    miner_id: str = ""
    proof_stake: float = 0.0  # For PoS mechanism
    
    def to_dict(self) -> dict:
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": [tx.to_dict() for tx in self.transactions],
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
            "miner_id": self.miner_id,
            "proof_stake": self.proof_stake
        }
    
    def hash(self) -> str:
        """Generate SHA-256 hash of block"""
        block_string = json.dumps(self.to_dict(), sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def get_transactions_root(self) -> str:
        """Calculate Merkle root of transactions"""
        if not self.transactions:
            return hashlib.sha256(b"").hexdigest()
        
        tx_hashes = [tx.hash() for tx in self.transactions]
        
        while len(tx_hashes) > 1:
            if len(tx_hashes) % 2 != 0:
                tx_hashes.append(tx_hashes[-1])
            
            new_hashes = []
            for i in range(0, len(tx_hashes), 2):
                combined = tx_hashes[i] + tx_hashes[i + 1]
                new_hash = hashlib.sha256(combined.encode()).hexdigest()
                new_hashes.append(new_hash)
            
            tx_hashes = new_hashes
        
        return tx_hashes[0]


class ProofOfWork:
    """Proof of Work consensus mechanism"""
    
    def __init__(self, difficulty: int = 4):
        self.difficulty = difficulty
        self.target = "0" * difficulty
    
    def mine_block(self, block: Block) -> Block:
        """Mine a block by finding nonce that produces hash with required difficulty"""
        print(f"Mining block {block.index} with difficulty {self.difficulty}...")
        start_time = time.time()
        
        while not block.hash().startswith(self.target):
            block.nonce += 1
        
        elapsed = time.time() - start_time
        print(f"Block {block.index} mined in {elapsed:.2f} seconds with nonce {block.nonce}")
        return block
    
    def validate_block(self, block: Block) -> bool:
        """Verify that block meets proof of work requirements"""
        return block.hash().startswith(self.target)


class ProofOfStake:
    """Proof of Stake consensus mechanism"""
    
    def __init__(self, min_stake: float = 100.0):
        self.min_stake = min_stake
        self.validator_stakes: Dict[str, float] = {}
    
    def register_validator(self, validator_id: str, stake: float) -> bool:
        """Register a validator with stake"""
        if stake < self.min_stake:
            return False
        self.validator_stakes[validator_id] = stake
        return True
    
    def select_validator(self) -> Optional[str]:
        """Select validator based on stake (weighted random)"""
        if not self.validator_stakes:
            return None
        
        # Weighted by stake
        total_stake = sum(self.validator_stakes.values())
        import random
        selection = random.uniform(0, total_stake)
        
        current = 0
        for validator_id, stake in self.validator_stakes.items():
            current += stake
            if selection <= current:
                return validator_id
        
        return list(self.validator_stakes.keys())[-1]
    
    def validate_block(self, block: Block, validator_id: str) -> bool:
        """Verify block was created by registered validator"""
        if validator_id not in self.validator_stakes:
            return False
        if block.miner_id != validator_id:
            return False
        return True


class PracticalByzantineFaultTolerance:
    """PBFT-inspired consensus for distributed validators"""
    
    def __init__(self, num_validators: int = 5, byzantine_tolerance: int = 1):
        self.num_validators = num_validators
        self.f = byzantine_tolerance  # Number of faulty nodes tolerated
        self.validators: Set[str] = set()
        self.prepare_messages: Dict[str, Set[str]] = {}
        self.commit_messages: Dict[str, Set[str]] = {}
    
    def register_validators(self, validator_ids: List[str]) -> None:
        """Register validators for consensus"""
        self.validators = set(validator_ids)
    
    def request_consensus(self, block_hash: str, proposer: str) -> bool:
        """
        Three-phase consensus: Pre-prepare, Prepare, Commit
        Returns True if consensus reached
        """
        if proposer not in self.validators:
            return False
        
        # Prepare phase - need 2f+1 prepare messages
        required_messages = 2 * self.f + 1
        
        self.prepare_messages[block_hash] = set()
        self.prepare_messages[block_hash].add(proposer)
        
        # Simulate preparation
        for validator in self.validators:
            if validator != proposer and len(self.prepare_messages[block_hash]) < required_messages:
                self.prepare_messages[block_hash].add(validator)
        
        if len(self.prepare_messages[block_hash]) < required_messages:
            return False
        
        # Commit phase
        self.commit_messages[block_hash] = set()
        for validator in self.prepare_messages[block_hash]:
            self.commit_messages[block_hash].add(validator)
        
        # Need 2f+1 commits
        return len(self.commit_messages[block_hash]) >= required_messages


class Blockchain:
    """Main blockchain implementation for investment trading"""
    
    def __init__(self, consensus_type: ConsensusType = ConsensusType.PROOF_OF_WORK, difficulty: int = 3):
        self.chain: List[Block] = []
        self.pending_transactions: List[Transaction] = []
        self.consensus_type = consensus_type
        
        # Initialize appropriate consensus mechanism
        if consensus_type == ConsensusType.PROOF_OF_WORK:
            self.consensus = ProofOfWork(difficulty=difficulty)
        elif consensus_type == ConsensusType.PROOF_OF_STAKE:
            self.consensus = ProofOfStake()
        else:
            self.consensus = PracticalByzantineFaultTolerance()
        
        # Create genesis block
        self.create_genesis_block()
    
    def create_genesis_block(self) -> None:
        """Create the first block in the chain"""
        genesis_block = Block(
            index=0,
            timestamp=datetime.now().isoformat(),
            transactions=[],
            previous_hash="0" * 64,
            miner_id="genesis"
        )
        
        if self.consensus_type == ConsensusType.PROOF_OF_WORK:
            genesis_block = self.consensus.mine_block(genesis_block)
        
        self.chain.append(genesis_block)
    
    def add_transaction(self, transaction: Transaction) -> bool:
        """Add transaction to pending pool"""
        if not self._validate_transaction(transaction):
            return False
        
        transaction.nonce = len(self.pending_transactions)
        self.pending_transactions.append(transaction)
        return True
    
    def _validate_transaction(self, transaction: Transaction) -> bool:
        """Validate transaction format and logic"""
        if transaction.quantity <= 0 or transaction.price <= 0:
            return False
        if transaction.tx_type not in ["buy", "sell"]:
            return False
        return True
    
    def mine_block(self, miner_id: str = "validator_0") -> Optional[Block]:
        """Create and mine a new block"""
        if not self.pending_transactions:
            print("No pending transactions to mine")
            return None
        
        new_block = Block(
            index=len(self.chain),
            timestamp=datetime.now().isoformat(),
            transactions=self.pending_transactions.copy(),
            previous_hash=self.chain[-1].hash(),
            miner_id=miner_id
        )
        
        # Apply consensus mechanism
        if self.consensus_type == ConsensusType.PROOF_OF_WORK:
            new_block = self.consensus.mine_block(new_block)
            if not self.consensus.validate_block(new_block):
                return None
        
        elif self.consensus_type == ConsensusType.PROOF_OF_STAKE:
            validator = self.consensus.select_validator()
            if not validator:
                return None
            new_block.miner_id = validator
            if not self.consensus.validate_block(new_block, validator):
                return None
        
        elif self.consensus_type == ConsensusType.PBFT:
            if not isinstance(self.consensus, PracticalByzantineFaultTolerance):
                return None
            if not self.consensus.request_consensus(new_block.hash(), miner_id):
                return None
        
        self.chain.append(new_block)
        self.pending_transactions = []
        
        return new_block
    
    def validate_chain(self) -> bool:
        """Validate entire blockchain integrity"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]
            
            # Check hash linkage
            if current_block.previous_hash != previous_block.hash():
                print(f"Invalid previous hash at block {i}")
                return False
            
            # Validate by consensus mechanism
            if self.consensus_type == ConsensusType.PROOF_OF_WORK:
                if not self.consensus.validate_block(current_block):
                    print(f"Invalid PoW at block {i}")
                    return False
        
        return True
    
    def get_balance(self, trader_id: str) -> Dict[str, float]:
        """Calculate trader's balance from blockchain transactions"""
        balance: Dict[str, float] = {}
        
        for block in self.chain:
            for tx in block.transactions:
                if tx.tx_type == "buy" and tx.trader_id == trader_id:
                    if tx.asset not in balance:
                        balance[tx.asset] = 0
                    balance[tx.asset] += tx.quantity
                
                elif tx.tx_type == "sell" and tx.trader_id == trader_id:
                    if tx.asset not in balance:
                        balance[tx.asset] = 0
                    balance[tx.asset] -= tx.quantity
        
        return balance
    
    def get_chain_state(self) -> dict:
        """Export full chain state"""
        return {
            "chain_length": len(self.chain),
            "consensus_type": self.consensus_type.value,
            "total_transactions": sum(len(block.transactions) for block in self.chain),
            "blocks": [block.to_dict() for block in self.chain],
            "pending_transactions": [tx.to_dict() for tx in self.pending_transactions]
        }


def demonstrate_blockchain():
    """Demonstrate blockchain functionality"""
    print("=" * 60)
    print("BLOCKCHAIN CONSENSUS DEMONSTRATION")
    print("=" * 60)
    
    # Create blockchain with Proof of Work
    print("\n1. PROOF OF WORK CONSENSUS")
    print("-" * 60)
    blockchain_pow = Blockchain(ConsensusType.PROOF_OF_WORK, difficulty=3)
    
    # Add transactions
    tx1 = Transaction(
        timestamp=datetime.now().isoformat(),
        trader_id="trader_alice",
        asset="APPL",
        quantity=100,
        price=150.25,
        tx_type="buy"
    )
    
    tx2 = Transaction(
        timestamp=datetime.now().isoformat(),
        trader_id="trader_bob",
        asset="GOOG",
        quantity=50,
        price=2800.00,
        tx_type="buy"
    )
    
    blockchain_pow.add_transaction(tx1)
    blockchain_pow.add_transaction(tx2)
    
    # Mine block
    mined_block = blockchain_pow.mine_block(miner_id="miner_0")
    if mined_block:
        print(f"✓ Block mined: {mined_block.hash()[:16]}...")
        print(f"  Transactions: {len(mined_block.transactions)}")
    
    # Validate chain
    is_valid = blockchain_pow.validate_chain()
    print(f"✓ Chain valid: {is_valid}")
    
    # Check balances
    print(f"✓ Alice's balance: {blockchain_pow.get_balance('trader_alice')}")
    print(f"✓ Bob's balance: {blockchain_pow.get_balance('trader_bob')}")
    
    # Demonstrate Proof of Stake
    print("\n2. PROOF OF STAKE CONSENSUS")
    print("-" * 60)
    blockchain_pos = Blockchain(ConsensusType.PROOF_OF_STAKE)
    
    # Register validators
    blockchain_pos.consensus.register_validator("validator_alice", 1000.0)
    blockchain_pos.consensus.register_validator("validator_bob", 500.0)
    blockchain_pos.consensus.register_validator("validator_charlie", 800.0)
    
    # Add and mine transactions
    tx3 = Transaction(
        timestamp=datetime.now().isoformat(),
        trader_id="trader_dave",
        asset="TSLA",
        quantity=25,
        price=250.00,
        tx_type="buy"
    )
    
    blockchain_pos.add_transaction(tx3)
    mined_block = blockchain_pos.mine_block()
    
    if mined_block:
        print(f"✓ Block mined by validator: {mined_block.miner_id}")
        print(f"✓ Block hash: {mined_block.hash()[:16]}...")
    
    print(f"✓ Chain valid: {blockchain_pos.validate_chain()}")
    
    # Demonstrate PBFT
    print("\n3. PRACTICAL BYZANTINE FAULT TOLERANCE")
    print("-" * 60)
    blockchain_pbft = Blockchain(ConsensusType.PBFT)
    
    # Register validators
    validators = ["v1", "v2", "v3", "v4", "v5"]
    blockchain_pbft.consensus.register_validators(validators)
    
    tx4 = Transaction(
        timestamp=datetime.now().isoformat(),
        trader_id="trader_eve",
        asset="MSFT",
        quantity=75,
        price=380.00,
        tx_type="buy"
    )
    
    blockchain_pbft.add_transaction(tx4)
    mined_block = blockchain_pbft.mine_block(miner_id="v1")
    
    if mined_block:
        print(f"✓ Consensus reached on block: {mined_block.hash()[:16]}...")
        print(f"✓ Proposed by: v1")
    
    print(f"✓ Chain valid: {blockchain_pbft.validate_chain()}")
    
    print("\n" + "=" * 60)
    print("DEMONSTRATION COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    demonstrate_blockchain()