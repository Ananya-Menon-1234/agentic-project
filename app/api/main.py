from dotenv import load_dotenv

load_dotenv() 

import os

import gradio as gr

from app.graph.workflow import build_graph

_graph = None 


def get_graph():
    global _graph
    if _graph is None:
        _graph = build_graph()
    return _graph


async def _run_query(query: str, thread_id: str) -> tuple[str, str, str, str, str]:
    app = get_graph()
    config = {
        "configurable": {"thread_id": thread_id or "default-user"},
        "run_name": "insight-query",
        "tags": ["gradio"],
        "metadata": {"thread_id": thread_id or "default-user"},
    }

    result = await app.ainvoke({"query": query}, config=config)

    health = result.get("health_report", "_(not requested)_")
    finance = result.get("finance_report", "_(not requested)_")
    productivity = result.get("productivity_report", "_(not requested)_")
    insight = result.get("insight", "_(no insight generated)_")
    action = result.get("action_taken", "none")

    return health, finance, productivity, insight, action


async def run_query(query: str, thread_id: str): #if user clicks on ask button without giving any input, it will return in the 5 blocks for 5 agents- 4 emoty's one None(action taken) else it will execute _run_query
    if not query or not query.strip():
        empty = "_(ask a question above)_"
        return empty, empty, empty, empty, "none"
    return await _run_query(query, thread_id)


EXAMPLE_QUESTIONS = [
    "What was my average sleep in July?",
    "What does a financial stress score mean?",
    "Why was my June so stressful?",
    "Have I been doing okay financially lately?",
]

with gr.Blocks(title="Personal Insight Agent") as demo: #gradip application is initialised as demo
    gr.Markdown(
        "# Personal Insight Agent\n"
        "Ask about your health, finances, or productivity. "
        "A coordinator routes your question to the right specialist agent(s), "
        "and an insight agent may schedule a reminder if something looks concerning."
    )

    with gr.Row():
        query_box = gr.Textbox(
            label="Your question",
            placeholder="e.g. How has my productivity been this month?",
            lines=2,
        )
        thread_box = gr.Textbox(
            label="Thread ID (memory key)",
            value="default-user",
            scale=0,
        )

    submit_btn = gr.Button("Ask", variant="primary")

    gr.Examples(examples=EXAMPLE_QUESTIONS, inputs=query_box)

    with gr.Row():
        health_out = gr.Textbox(label="Health report", lines=4)
        finance_out = gr.Textbox(label="Finance report", lines=4)
        productivity_out = gr.Textbox(label="Productivity report", lines=4)

    insight_out = gr.Textbox(label="Insight (overall summary)", lines=4)
    action_out = gr.Textbox(label="Action taken", lines=2)

    submit_btn.click(
        fn=run_query,
        inputs=[query_box, thread_box],
        outputs=[health_out, finance_out, productivity_out, insight_out, action_out],
    )
    query_box.submit(
        fn=run_query,
        inputs=[query_box, thread_box],
        outputs=[health_out, finance_out, productivity_out, insight_out, action_out],
    )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    print(f"Starting Gradio on port {port}", flush=True)
    demo.launch(server_name="0.0.0.0", server_port=port)