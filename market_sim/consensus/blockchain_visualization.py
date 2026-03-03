"""
Blockchain Visualization and Analysis Tools
Includes visualization of blockchain state, consensus performance, and trading patterns
"""

import json
from datetime import datetime
from typing import List, Dict
from blockchain_consensus import Blockchain, ConsensusType, Transaction


class BlockchainAnalyzer:
    """Analyze blockchain state and transactions"""
    
    def __init__(self, blockchain: Blockchain):
        self.blockchain = blockchain
    
    def get_statistics(self) -> Dict:
        """Get comprehensive blockchain statistics"""
        total_blocks = len(self.blockchain.chain)
        total_txs = sum(len(block.transactions) for block in self.blockchain.chain)
        
        # Calculate stats per consensus type
        stats = {
            "total_blocks": total_blocks,
            "total_transactions": total_txs,
            "consensus_type": self.blockchain.consensus_type.value,
            "pending_transactions": len(self.blockchain.pending_transactions),
            "avg_transactions_per_block": total_txs / total_blocks if total_blocks > 0 else 0,
            "chain_valid": self.blockchain.validate_chain()
        }
        
        return stats
    
    def get_trader_activity(self) -> Dict[str, Dict]:
        """Get activity summary per trader"""
        activity = {}
        
        for block in self.blockchain.chain:
            for tx in block.transactions:
                if tx.trader_id not in activity:
                    activity[tx.trader_id] = {
                        "trades": 0,
                        "total_value": 0.0,
                        "assets": set(),
                        "buys": 0,
                        "sells": 0
                    }
                
                activity[tx.trader_id]["trades"] += 1
                activity[tx.trader_id]["total_value"] += tx.quantity * tx.price
                activity[tx.trader_id]["assets"].add(tx.asset)
                
                if tx.tx_type == "buy":
                    activity[tx.trader_id]["buys"] += 1
                else:
                    activity[tx.trader_id]["sells"] += 1
        
        # Convert sets to lists for serialization
        for trader in activity:
            activity[trader]["assets"] = list(activity[trader]["assets"])
        
        return activity
    
    def get_asset_volume(self) -> Dict[str, float]:
        """Get trading volume per asset"""
        volumes = {}
        
        for block in self.blockchain.chain:
            for tx in block.transactions:
                if tx.asset not in volumes:
                    volumes[tx.asset] = 0.0
                volumes[tx.asset] += tx.quantity * tx.price
        
        return volumes
    
    def get_price_statistics(self) -> Dict[str, Dict]:
        """Get price statistics per asset"""
        stats = {}
        
        for block in self.blockchain.chain:
            for tx in block.transactions:
                if tx.asset not in stats:
                    stats[tx.asset] = {
                        "prices": [],
                        "min": float('inf'),
                        "max": 0.0,
                        "avg": 0.0
                    }
                
                stats[tx.asset]["prices"].append(tx.price)
                stats[tx.asset]["min"] = min(stats[tx.asset]["min"], tx.price)
                stats[tx.asset]["max"] = max(stats[tx.asset]["max"], tx.price)
        
        # Calculate averages
        for asset in stats:
            prices = stats[asset]["prices"]
            stats[asset]["avg"] = sum(prices) / len(prices) if prices else 0.0
            stats[asset]["count"] = len(prices)
            del stats[asset]["prices"]  # Remove raw prices for cleaner output
        
        return stats
    
    def generate_report(self) -> str:
        """Generate human-readable blockchain report"""
        report = []
        report.append("=" * 70)
        report.append("BLOCKCHAIN ANALYSIS REPORT")
        report.append("=" * 70)
        report.append(f"Generated: {datetime.now().isoformat()}")
        report.append("")
        
        # Statistics
        stats = self.get_statistics()
        report.append("BLOCKCHAIN STATISTICS")
        report.append("-" * 70)
        report.append(f"Total Blocks: {stats['total_blocks']}")
        report.append(f"Total Transactions: {stats['total_transactions']}")
        report.append(f"Pending Transactions: {stats['pending_transactions']}")
        report.append(f"Consensus Type: {stats['consensus_type'].upper()}")
        report.append(f"Avg Transactions/Block: {stats['avg_transactions_per_block']:.2f}")
        report.append(f"Chain Valid: {stats['chain_valid']}")
        report.append("")
        
        # Trader Activity
        activity = self.get_trader_activity()
        report.append("TRADER ACTIVITY")
        report.append("-" * 70)
        for trader, data in sorted(activity.items()):
            report.append(f"\n{trader}:")
            report.append(f"  Total Trades: {data['trades']}")
            report.append(f"  Buy Orders: {data['buys']}")
            report.append(f"  Sell Orders: {data['sells']}")
            report.append(f"  Total Value: ${data['total_value']:,.2f}")
            report.append(f"  Assets Traded: {', '.join(sorted(data['assets']))}")
        report.append("")
        
        # Asset Volume
        volumes = self.get_asset_volume()
        report.append("ASSET TRADING VOLUME")
        report.append("-" * 70)
        for asset, volume in sorted(volumes.items(), key=lambda x: x[1], reverse=True):
            report.append(f"{asset}: ${volume:,.2f}")
        report.append("")
        
        # Price Statistics
        prices = self.get_price_statistics()
        report.append("PRICE STATISTICS BY ASSET")
        report.append("-" * 70)
        for asset, stats_data in sorted(prices.items()):
            report.append(f"\n{asset}:")
            report.append(f"  Transactions: {stats_data['count']}")
            report.append(f"  Min Price: ${stats_data['min']:.2f}")
            report.append(f"  Max Price: ${stats_data['max']:.2f}")
            report.append(f"  Avg Price: ${stats_data['avg']:.2f}")
        
        report.append("\n" + "=" * 70)
        
        return "\n".join(report)


def create_ascii_visualization(blockchain: Blockchain) -> str:
    """Create ASCII visualization of blockchain"""
    lines = []
    lines.append("\nBLOCKCHAIN VISUALIZATION")
    lines.append("=" * 70)
    
    for block in blockchain.chain:
        lines.append(f"\n[BLOCK {block.index}]")
        lines.append(f"├─ Hash: {block.hash()[:16]}...")
        lines.append(f"├─ Prev Hash: {block.previous_hash[:16]}...")
        lines.append(f"├─ Timestamp: {block.timestamp}")
        lines.append(f"├─ Miner: {block.miner_id}")
        lines.append(f"├─ Nonce: {block.nonce}")
        lines.append(f"└─ Transactions: {len(block.transactions)}")
        
        for i, tx in enumerate(block.transactions):
            is_last = i == len(block.transactions) - 1
            prefix = "    └─" if is_last else "    ├─"
            lines.append(f"{prefix} TX: {tx.trader_id} {tx.tx_type.upper()} {tx.quantity} {tx.asset} @ ${tx.price:.2f}")
    
    lines.append("\n" + "=" * 70)
    return "\n".join(lines)


def export_blockchain_json(blockchain: Blockchain, filename: str = "blockchain_export.json"):
    """Export blockchain to JSON"""
    state = blockchain.get_chain_state()
    with open(filename, 'w') as f:
        json.dump(state, f, indent=2)
    print(f"Blockchain exported to {filename}")


def generate_summary_statistics(blockchain: Blockchain) -> Dict:
    """Generate summary statistics for testing report"""
    analyzer = BlockchainAnalyzer(blockchain)
    
    return {
        "statistics": analyzer.get_statistics(),
        "trader_activity": analyzer.get_trader_activity(),
        "asset_volumes": analyzer.get_asset_volume(),
        "price_stats": analyzer.get_price_statistics()
    }


if __name__ == "__main__":
    # Create sample blockchain and analyze
    from blockchain_consensus import Transaction
    
    blockchain = Blockchain(ConsensusType.PROOF_OF_WORK, difficulty=2)
    
    # Add sample transactions
    assets = ["APPL", "GOOG", "MSFT", "TSLA", "AMZN"]
    traders = ["alice", "bob", "charlie", "diana", "evan"]
    
    for i in range(15):
        asset = assets[i % len(assets)]
        trader = traders[i % len(traders)]
        tx = Transaction(
            timestamp=datetime.now().isoformat(),
            trader_id=f"trader_{trader}",
            asset=asset,
            quantity=100 + i*10,
            price=100 + i*5,
            tx_type="buy" if i % 2 == 0 else "sell"
        )
        blockchain.add_transaction(tx)
        
        if (i + 1) % 3 == 0:
            blockchain.mine_block(f"miner_{i % 3}")
    
    # Generate analysis
    analyzer = BlockchainAnalyzer(blockchain)
    print(analyzer.generate_report())
    print(create_ascii_visualization(blockchain))
    
    # Export
    export_blockchain_json(blockchain, "/home/claude/torbellino-solution/blockchain_export.json")