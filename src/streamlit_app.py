"""
Streamlit web interface for MADS
"""
import streamlit as st
import sys
from orchestration.debate_graph import run_debate
from config import GROQ_API_KEY
import json
from datetime import datetime

st.set_page_config(
    page_title="MADS - Multi-Agent Debate System",
    page_icon="🤖",
    layout="wide"
)

def main():
    st.title("🤖 Multi-Agent Debate System (MADS)")
    st.markdown("### Traffic Congestion Problem Solver for Islamabad")
    
    # Sidebar
    with st.sidebar:
        st.header("About MADS")
        st.markdown("""
        This system uses multiple AI agents to debate and solve complex problems:
        
        **Agents:**
        - 2 Proposers (generate solutions)
        - 2 Critics (evaluate proposals)
        - 1 Juror (final decision)
        
        **Process:**
        1. Evidence gathering
        2. Proposal generation
        3. Critical evaluation
        4. Rebuttal & refinement
        5. Final synthesis
        """)
        
        st.divider()
        
        st.header("Team")
        st.markdown("""
        - Meeran Ali (21i-1743)
        - Abdul Rehman (21i-1780)
        - Taimoor Ali Atta (21i-1754)
        """)
    
    # Check API key
    if not GROQ_API_KEY:
        st.error("⚠️ GROQ_API_KEY not found! Please set it in your .env file")
        st.stop()
    
    # Problem input
    st.markdown("---")
    problem = st.text_area(
        "Problem Statement",
        value="How can we reduce traffic congestion in Islamabad?",
        height=100,
        help="Enter the problem you want the agents to debate"
    )
    
    # Run button
    if st.button("🚀 Start Debate", type="primary", use_container_width=True):
        if not problem.strip():
            st.error("Please enter a problem statement")
            st.stop()
        
        with st.spinner("Running debate... This may take 2-3 minutes..."):
            try:
                result = run_debate(problem)
                
                # Store in session state
                st.session_state['result'] = result
                st.session_state['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                st.success("✅ Debate completed!")
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.exception(e)
    
    # Display results if available
    if 'result' in st.session_state:
        result = st.session_state['result']
        
        st.markdown("---")
        st.markdown(f"*Completed at: {st.session_state['timestamp']}*")
        
        # Tabs for different views
        tab1, tab2, tab3, tab4 = st.tabs([
            "📋 Final Recommendation", 
            "💬 Full Debate", 
            "📊 Proposals",
            "💾 Export"
        ])
        
        with tab1:
            st.header("Final Recommendation")
            st.markdown(result['final_recommendation'])
        
        with tab2:
            st.header("Complete Debate Transcript")
            for entry in result['debate_log']:
                if entry.startswith("==="):
                    st.markdown(f"### {entry}")
                elif entry.startswith("["):
                    st.markdown(f"**{entry}**")
                else:
                    st.markdown(entry)
        
        with tab3:
            st.header("Proposals Breakdown")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Proposals")
                for p in result.get('proposals', []):
                    with st.expander(f"👤 {p['agent']}"):
                        st.write(p['content'])
            
            with col2:
                st.subheader("Critiques")
                for c in result.get('critiques', []):
                    with st.expander(f"🔍 {c['agent']}"):
                        st.write(c['content'])
            
            st.subheader("Rebuttals")
            for r in result.get('rebuttals', []):
                with st.expander(f"↩️ {r['agent']}"):
                    st.write(r['content'])
        
        with tab4:
            st.header("Export Results")
            
            # JSON export
            json_str = json.dumps(result, indent=2)
            st.download_button(
                label="📥 Download JSON",
                data=json_str,
                file_name=f"debate_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
            
            # Text export
            text_export = f"""MULTI-AGENT DEBATE SYSTEM - RESULTS
Problem: {result['problem']}
Timestamp: {st.session_state['timestamp']}

{'='*80}
FINAL RECOMMENDATION
{'='*80}
{result['final_recommendation']}

{'='*80}
COMPLETE DEBATE TRANSCRIPT
{'='*80}
{chr(10).join(result['debate_log'])}
"""
            st.download_button(
                label="📥 Download TXT",
                data=text_export,
                file_name=f"debate_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )

if __name__ == "__main__":
    main()