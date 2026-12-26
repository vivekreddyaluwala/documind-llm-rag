from pathlib import Path
from functools import partial
import streamlit as st
from documind.loaders import load_document
from documind.retrieval import BM25, chunk_pages
from documind.engine import answer_question, ollama_chat

st.set_page_config(page_title="DocuMind | Research assistant", page_icon="📚", layout="wide")
st.title("DocuMind")
st.caption("Ask your documents. Inspect the evidence.")
with st.sidebar:
    st.header("Knowledge base")
    files = st.file_uploader("Upload documents", type=["pdf","txt","md"], accept_multiple_files=True)
    demo = st.checkbox("Use sample research guide", value=True)
    st.divider()
    st.header("Model settings")
    mode = st.radio("Mode", ["LLM answer", "Retrieval only"])
    model = st.text_input("Ollama model", "llama3.2")
    k = st.slider("Passages to retrieve", 1, 8, 4)
    st.caption("LLM mode needs Ollama running on your device. Retrieval-only mode needs no model.")
pages = []
if demo:
    sample = Path(__file__).parent / "examples" / "field-guide.md"
    pages.extend(load_document(sample.name, sample.read_bytes()))
for file in files:
    try:
        pages.extend(load_document(file.name, file.getvalue()))
    except Exception as exc:
        st.warning(f"Could not read {file.name}: {exc}")
chunks = chunk_pages(pages)
index = BM25(chunks)
left,right = st.columns(2)
left.metric("Documents / files", len(files)+int(demo))
right.metric("Indexed passages", len(chunks))
with st.form("question"):
    question = st.text_input("Question", placeholder="How is the final report evaluated?")
    submit = st.form_submit_button("Search documents", type="primary")
if submit:
    if not question.strip() or not chunks:
        st.warning("Provide a question and at least one readable document.")
    else:
        hits = index.search(question, k)
        if mode == "LLM answer":
            try:
                with st.spinner("Generating a grounded answer…"):
                    answer,hits = answer_question(question,index,partial(ollama_chat,model=model),k)
                st.subheader("Answer")
                st.text(answer.text)
                if answer.citations:
                    st.caption("Cited evidence: " + ", ".join(answer.citations))
            except RuntimeError as err:
                st.error(str(err))
        else:
            st.info("Retrieval-only mode: these are retrieved passages, not an LLM-generated answer.")
        st.subheader("Evidence")
        if not hits:
            st.info("No matching passages were found.")
        for chunk, score in hits:
            with st.expander(f"{chunk.id} · {chunk.source} · page {chunk.page} · BM25 {score:.2f}", expanded=True):
                st.text(chunk.text)
