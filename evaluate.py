"""Offline retrieval evaluation and optional live-model QA evaluation."""
import argparse
from documind.retrieval import BM25, chunk_pages
from documind.engine import answer_question, ollama_chat
from functools import partial

PAGES = [("application.txt",1,"The Aurora mentorship application deadline is 28 February."),
         ("budget.txt",1,"The monthly cloud budget is 4000 credits."),
         ("evaluation.txt",1,"Methodology accounts for 40 percent of the report grade."),
         ("meeting.txt",1,"Weekly mentorship sessions are on Wednesday.")]
CASES = [
    ("What is the application deadline?", "application.txt","28 February"),
    ("What is the monthly cloud budget?", "budget.txt","4000"),
    ("How much is methodology worth?", "evaluation.txt","40"),
    ("When are weekly mentorship sessions?", "meeting.txt","Wednesday"),
    ("What is the capital of Mars?", None,None),
]
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--live",action="store_true")
    parser.add_argument("--model",default="llama3.2")
    args=parser.parse_args()
    index=BM25(chunk_pages(PAGES))
    known=0; hits1=0; hits3=0; negatives=0; abstentions=0; live_pass=0
    for question,source,expected in CASES:
        hits=index.search(question,3)
        if source:
            known+=1
            hits1+=bool(hits and hits[0][0].source==source)
            hits3+=any(c.source==source for c,_ in hits)
        else:
            negatives+=1
            abstentions+=not hits
        if args.live:
            answer,_=answer_question(question,index,partial(ollama_chat,model=args.model),3)
            correct_citation=any(c.id in answer.citations and c.source==source for c,_ in hits)
            passed=(answer.supported and expected.lower() in answer.text.lower() and correct_citation) if source else not answer.supported
            live_pass+=bool(passed)
            print(("PASS" if passed else "FAIL"),question, answer.text)
    print(f"Recall@1: {hits1}/{known}")
    print(f"Recall@3: {hits3}/{known}")
    print(f"No-match abstention: {abstentions}/{negatives}")
    if args.live:
        print(f"Live QA heuristic pass: {live_pass}/{len(CASES)}")
    else:
        print("Live LLM quality: not evaluated (use --live).")
    return 0 if hits1==known and hits3==known and abstentions==negatives else 1

if __name__=="__main__":
    raise SystemExit(main())
