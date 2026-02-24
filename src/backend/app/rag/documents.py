"""
Document Manager for RAG
Handles document ingestion, chunking, and storage
"""
import os
import json
from typing import List, Dict, Any
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class DocumentManager:
    """
    Manages documents for RAG system
    Handles loading, chunking, and preparing documents
    """
    
    def __init__(self, data_dir: str = "Data/knowledge_base"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.documents: List[Dict[str, Any]] = []
    
    def load_documents(self) -> List[Dict[str, Any]]:
        """
        Load all documents from knowledge base
        Returns list of documents with content and metadata
        """
        documents = []
        
        # Load markdown files
        for md_file in self.data_dir.glob("*.md"):
            try:
                content = md_file.read_text(encoding='utf-8')
                documents.append({
                    "id": f"md_{md_file.stem}",
                    "content": content,
                    "metadata": {
                        "source": str(md_file),
                        "type": "markdown",
                        "title": md_file.stem.replace('_', ' ').title()
                    }
                })
                logger.info(f"Loaded document: {md_file.name}")
            except Exception as e:
                logger.error(f"Failed to load {md_file}: {e}")
        
        # Load text files
        for txt_file in self.data_dir.glob("*.txt"):
            try:
                content = txt_file.read_text(encoding='utf-8')
                documents.append({
                    "id": f"txt_{txt_file.stem}",
                    "content": content,
                    "metadata": {
                        "source": str(txt_file),
                        "type": "text",
                        "title": txt_file.stem.replace('_', ' ').title()
                    }
                })
                logger.info(f"Loaded document: {txt_file.name}")
            except Exception as e:
                logger.error(f"Failed to load {txt_file}: {e}")
        
        # Load JSON files
        for json_file in self.data_dir.glob("*.json"):
            try:
                data = json.loads(json_file.read_text(encoding='utf-8'))
                if isinstance(data, list):
                    for i, item in enumerate(data):
                        documents.append({
                            "id": f"json_{json_file.stem}_{i}",
                            "content": json.dumps(item, indent=2),
                            "metadata": {
                                "source": str(json_file),
                                "type": "json",
                                "title": item.get('title', f"{json_file.stem} {i}")
                            }
                        })
                else:
                    documents.append({
                        "id": f"json_{json_file.stem}",
                        "content": json.dumps(data, indent=2),
                        "metadata": {
                            "source": str(json_file),
                            "type": "json",
                            "title": data.get('title', json_file.stem)
                        }
                    })
                logger.info(f"Loaded document: {json_file.name}")
            except Exception as e:
                logger.error(f"Failed to load {json_file}: {e}")
        
        self.documents = documents
        logger.info(f"Total documents loaded: {len(documents)}")
        return documents
    
    def chunk_documents(self, chunk_size: int = 500, overlap: int = 50) -> List[Dict[str, Any]]:
        """
        Split documents into chunks for better retrieval
        Uses simple character-based chunking with overlap
        """
        chunks = []
        
        for doc in self.documents:
            content = doc["content"]
            doc_id = doc["id"]
            metadata = doc["metadata"]
            
            # Simple character-based chunking
            start = 0
            chunk_num = 0
            
            while start < len(content):
                end = start + chunk_size
                chunk_content = content[start:end]
                
                # Try to break at sentence boundary
                if end < len(content):
                    # Look for sentence ending
                    last_period = chunk_content.rfind('.')
                    last_newline = chunk_content.rfind('\n')
                    break_point = max(last_period, last_newline)
                    
                    if break_point > chunk_size * 0.5:  # Only if we're past halfway
                        chunk_content = chunk_content[:break_point + 1]
                        end = start + break_point + 1
                
                chunks.append({
                    "id": f"{doc_id}_chunk_{chunk_num}",
                    "content": chunk_content.strip(),
                    "metadata": {
                        **metadata,
                        "chunk_num": chunk_num,
                        "parent_doc": doc_id,
                        "start_char": start,
                        "end_char": end
                    }
                })
                
                start = end - overlap  # Move forward with overlap
                chunk_num += 1
        
        logger.info(f"Created {len(chunks)} chunks from {len(self.documents)} documents")
        return chunks
    
    def create_sample_documents(self):
        """Create sample knowledge base documents for testing"""
        
        # Sample loan FAQ
        loan_faq = """# Finova Loan FAQ

## Personal Loan
Personal loans can be used for any purpose including medical emergencies, travel, education, or debt consolidation.
Interest rates start from 10.5% per annum.
Maximum loan amount is ₹10 Lakhs.
Repayment tenure ranges from 12 to 60 months.

## Home Loan
Home loans are available for purchase, construction, or renovation of residential property.
Interest rates start from 8.5% per annum.
Maximum loan amount is ₹5 Crores.
Repayment tenure can be up to 30 years.
You can get tax benefits under Section 80C and Section 24.

## Car Loan
Car loans are available for new and used cars.
Interest rates start from 9.0% per annum.
Maximum loan amount is ₹50 Lakhs or 90% of car value.
Repayment tenure ranges from 12 to 84 months.

## Education Loan
Education loans cover tuition fees, living expenses, and other education-related costs.
Interest rates start from 8.0% per annum.
Maximum loan amount is ₹20 Lakhs for domestic education, ₹1 Crore for abroad.
Moratorium period available during course duration + 1 year.
"""
        
        # Sample EMI information
        emi_guide = """# EMI Guide

## What is EMI?
EMI (Equated Monthly Installment) is the fixed payment amount made by a borrower to a lender at a specified date each calendar month.

## EMI Calculation Formula
EMI = P × r × (1 + r)^n / ((1 + r)^n - 1)
Where:
- P = Principal loan amount
- r = Monthly interest rate (annual rate / 12 / 100)
- n = Loan tenure in months

## Late Payment Consequences
Late EMI payments attract penalty of 0.1% per day on the overdue amount.
Continuous default may affect your credit score.
Legal action may be initiated for willful defaults.

## Prepayment Options
You can prepay your loan after 6 months from disbursement.
Prepayment charges: 2% for fixed rate loans, 0% for floating rate loans.
No prepayment penalty for amounts less than 25% of principal in a year.
"""
        
        # Sample credit score guide
        credit_guide = """# Credit Score Guide

## Understanding Credit Score
Credit score ranges from 300 to 850.
750+ is considered excellent.
700-749 is considered good.
650-699 is considered fair.
Below 650 needs improvement.

## Factors Affecting Credit Score
Payment History (35%): Timely repayment of loans and credit cards.
Credit Utilization (30%): Keep credit card usage below 30%.
Length of Credit History (15%): Longer history is better.
Credit Mix (10%): Having different types of credit helps.
New Credit (10%): Too many recent inquiries can hurt.

## How to Improve Credit Score
Pay all EMIs and credit card bills on time.
Keep credit utilization ratio low.
Don't close old credit cards.
Limit the number of loan applications.
Check your credit report regularly for errors.

## Benefits of Good Credit Score
Lower interest rates on loans.
Higher loan approval chances.
Better credit card offers.
Faster loan processing.
Higher loan amounts eligibility.
"""
        
        # Write documents
        (self.data_dir / "loan_faq.md").write_text(loan_faq, encoding='utf-8')
        (self.data_dir / "emi_guide.md").write_text(emi_guide, encoding='utf-8')
        (self.data_dir / "credit_guide.md").write_text(credit_guide, encoding='utf-8')
        
        logger.info(f"Created sample documents in {self.data_dir}")
    
    def add_document(self, content: str, metadata: Dict[str, Any], doc_id: str = None) -> str:
        """Add a new document to the knowledge base"""
        if doc_id is None:
            doc_id = f"doc_{len(self.documents)}"
        
        self.documents.append({
            "id": doc_id,
            "content": content,
            "metadata": metadata
        })
        
        # Save to file
        file_path = self.data_dir / f"{doc_id}.txt"
        file_path.write_text(content, encoding='utf-8')
        
        return doc_id
    
    def get_document_count(self) -> int:
        """Get total number of documents"""
        return len(self.documents)
