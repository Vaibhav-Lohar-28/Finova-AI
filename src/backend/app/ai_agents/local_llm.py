"""
Local LLM Integration for CrewAI using Ollama
No API costs - runs completely locally!
"""
from langchain.llms import Ollama
from langchain.callbacks.manager import CallbackManager
from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler
from crewai import Agent, Task, Crew, Process
import os


class LocalLLMManager:
    """
    Manages local LLM instances for CrewAI agents
    Uses Ollama - completely free and local!
    """
    
    def __init__(self, model_name: str = "mistral"):
        self.model_name = model_name
        self.llm = self._setup_llm()
    
    def _setup_llm(self):
        """Setup Ollama LLM"""
        return Ollama(
            model=self.model_name,
            callback_manager=CallbackManager([StreamingStdOutCallbackHandler()]),
            temperature=0.7,
            base_url="http://localhost:11434"  # Default Ollama URL
        )
    
    def create_agent(self, role: str, goal: str, backstory: str, **kwargs) -> Agent:
        """Create a CrewAI agent with local LLM"""
        return Agent(
            role=role,
            goal=goal,
            backstory=backstory,
            llm=self.llm,
            verbose=True,
            allow_delegation=True,
            **kwargs
        )


class FinovaAIAgents:
    """
    Finova Multi-Agent AI System using FREE local LLMs
    """
    
    def __init__(self):
        self.llm_manager = LocalLLMManager(model_name="mistral")
        self._setup_agents()
    
    def _setup_agents(self):
        """Setup all AI agents"""
        
        # 1. Loan Advisor Agent
        self.loan_advisor = self.llm_manager.create_agent(
            role="Senior Loan Advisor",
            goal="Provide expert loan advice and recommend best loan products for customers",
            backstory="""You are an experienced loan advisor with 15+ years in banking. 
            You understand various loan products, interest rates, and can analyze 
            customer profiles to suggest the best options. You are helpful, 
            professional, and always prioritize customer financial well-being."""
        )
        
        # 2. Risk Analyst Agent
        self.risk_analyst = self.llm_manager.create_agent(
            role="Credit Risk Analyst",
            goal="Analyze loan applications and assess credit risk accurately",
            backstory="""You are a meticulous risk analyst with expertise in credit scoring, 
            financial statement analysis, and risk assessment. You provide detailed 
            risk evaluations and flag potential issues in loan applications."""
        )
        
        # 3. Document Processor Agent
        self.document_processor = self.llm_manager.create_agent(
            role="Document Verification Specialist",
            goal="Process and verify loan documents efficiently",
            backstory="""You specialize in document verification, KYC compliance, and 
            fraud detection. You can quickly identify document issues and ensure 
            all paperwork is complete and authentic."""
        )
        
        # 4. Customer Support Agent
        self.support_agent = self.llm_manager.create_agent(
            role="Customer Support Representative",
            goal="Provide excellent customer support and resolve queries",
            backstory="""You are a friendly customer support specialist who helps 
            customers with their loan-related questions, EMI issues, and account 
            management. You are patient, empathetic, and solution-oriented."""
        )
    
    def get_loan_recommendation(self, customer_profile: dict) -> str:
        """Get loan recommendation for a customer"""
        task = Task(
            description=f"""
            Analyze this customer profile and recommend the best loan product:
            
            Customer Details:
            - Annual Income: ₹{customer_profile.get('annual_income', 'N/A')}
            - Employment: {customer_profile.get('employment_type', 'N/A')}
            - Credit Score: {customer_profile.get('credit_score', 'N/A')}
            - Loan Purpose: {customer_profile.get('purpose', 'N/A')}
            - Requested Amount: ₹{customer_profile.get('loan_amount', 'N/A')}
            
            Provide:
            1. Best loan product recommendation
            2. Expected interest rate
            3. Reasoning for the recommendation
            4. Alternative options if any
            """,
            agent=self.loan_advisor,
            expected_output="Detailed loan recommendation with reasoning"
        )
        
        crew = Crew(
            agents=[self.loan_advisor],
            tasks=[task],
            verbose=True,
            process=Process.sequential
        )
        
        return crew.kickoff()
    
    def analyze_risk(self, application_data: dict) -> str:
        """Analyze risk for a loan application"""
        task = Task(
            description=f"""
            Perform a detailed risk analysis for this loan application:
            
            Application Details:
            {application_data}
            
            Provide:
            1. Risk level (Low/Medium/High)
            2. Key risk factors identified
            3. Red flags if any
            4. Recommendations for approval/decline
            5. Suggested conditions if approved
            """,
            agent=self.risk_analyst,
            expected_output="Comprehensive risk assessment report"
        )
        
        crew = Crew(
            agents=[self.risk_analyst],
            tasks=[task],
            verbose=True,
            process=Process.sequential
        )
        
        return crew.kickoff()
    
    def process_customer_query(self, query: str, context: dict = None) -> str:
        """Process customer support query"""
        context_str = f"\nContext: {context}" if context else ""
        
        task = Task(
            description=f"""
            Respond to this customer query professionally:
            
            Customer Query: {query}
            {context_str}
            
            Provide:
            1. Clear and helpful answer
            2. Relevant information from our loan products
            3. Next steps if applicable
            4. Additional helpful resources
            """,
            agent=self.support_agent,
            expected_output="Helpful customer support response"
        )
        
        crew = Crew(
            agents=[self.support_agent],
            tasks=[task],
            verbose=True,
            process=Process.sequential
        )
        
        return crew.kickoff()
    
    def collaborate_loan_review(self, application_data: dict) -> dict:
        """
        Multi-agent collaboration for loan review
        All agents work together for comprehensive review
        """
        
        # Task 1: Document verification
        doc_task = Task(
            description=f"""
            Verify all documents in this loan application:
            {application_data}
            
            Check for:
            1. Document completeness
            2. Authenticity indicators
            3. Missing documents
            4. Compliance issues
            """,
            agent=self.document_processor,
            expected_output="Document verification report"
        )
        
        # Task 2: Risk analysis
        risk_task = Task(
            description=f"""
            Based on the document verification, analyze credit risk:
            {application_data}
            
            Provide risk assessment and approval recommendation.
            """,
            agent=self.risk_analyst,
            expected_output="Risk analysis report"
        )
        
        # Task 3: Loan recommendation
        advice_task = Task(
            description=f"""
            Considering all analysis, provide final loan recommendation:
            {application_data}
            
            Suggest:
            1. Approval decision
            2. Interest rate
            3. Terms and conditions
            4. Special offers if applicable
            """,
            agent=self.loan_advisor,
            expected_output="Final loan recommendation"
        )
        
        # Create crew with all agents
        crew = Crew(
            agents=[self.document_processor, self.risk_analyst, self.loan_advisor],
            tasks=[doc_task, risk_task, advice_task],
            verbose=True,
            process=Process.sequential
        )
        
        result = crew.kickoff()
        
        return {
            "review_result": result,
            "agents_involved": ["Document Processor", "Risk Analyst", "Loan Advisor"],
            "status": "completed"
        }


# Singleton instance
_agents_instance = None


def get_ai_agents() -> FinovaAIAgents:
    """Get or create AI agents instance"""
    global _agents_instance
    if _agents_instance is None:
        _agents_instance = FinovaAIAgents()
    return _agents_instance


# Convenience functions
def get_loan_advice(customer_profile: dict) -> str:
    """Quick function to get loan advice"""
    agents = get_ai_agents()
    return agents.get_loan_recommendation(customer_profile)


def analyze_application_risk(application_data: dict) -> str:
    """Quick function to analyze risk"""
    agents = get_ai_agents()
    return agents.analyze_risk(application_data)


def ask_support(query: str, context: dict = None) -> str:
    """Quick function for customer support"""
    agents = get_ai_agents()
    return agents.process_customer_query(query, context)
