import streamlit as st

from router import route_question


st.set_page_config(
    page_title="Integrated SQL + RAG Assistant",
    page_icon="🤖",
    layout="wide",
)

st.title("🤖 Integrated SQL + RAG Assistant")

st.write(
    "Ask questions about your e-commerce database "
    "or your indexed documents."
)

question = st.text_area(
    "Enter your question",
    placeholder="Example: What is the total number of orders?",
    height=100,
)

if st.button("Submit Question", type="primary"):
    if not question.strip():
        st.warning("Please enter a question.")

    else:
        with st.spinner("Processing your question..."):
            response = route_question(question)

        st.subheader("Answer")
        st.write(response.answer)

        st.caption(f"Routing decision: {response.route}")

        if response.error:
            st.error(response.error)

        if response.route == "sql" and response.result_data:
            st.subheader("Verified SQL Results")

            verified_data = response.result_data.get(
                "verified_data"
            )

            insight = response.result_data.get("insight")

            if verified_data is not None:
                st.json(verified_data)

            if insight:
                st.subheader("Business Insight")
                st.write(insight.get("summary", ""))

                st.write("Key Points")
                for point in insight.get("key_points", []):
                    st.write(f"- {point}")

                st.write("Recommendation")
                st.write(insight.get("recommendation", ""))

            if response.usage_data:
                with st.expander("Token and Cost Usage"):
                    st.json(response.usage_data)

        if response.route == "rag" and response.sources:
            st.subheader("Document Sources")

            for source in response.sources:
                st.write(f"**{source.citation_id}**")
                st.write(f"Source: {source.source}")
                st.write(f"Chunk: {source.chunk_index}")

                if source.page_label:
                    st.write(f"Page: {source.page_label}")

                st.divider()
