
import streamlit as st
import pandas as pd
from verity_engine import analyze_text

st.set_page_config(
    page_title="VERITY | Writing Analyzer",
    page_icon="🔬",
    layout="wide"
)

st.title("🔬 VERITY")
st.subheader("Writing Intelligence & Analysis")
st.write(
    "Explore your writing through vocabulary, sentence structure, "
    "repetition, and readability analysis."
)

st.divider()

sample_text = (
    "Paste your writing here to begin analyzing it. "
    "VERITY will examine sentence structure, vocabulary, "
    "repeated words, and readability."
)

text = st.text_area(
    "Enter your text",
    height=250,
    placeholder="Paste your essay, paragraph, or other writing here..."
)

analyze_button = st.button(
    "Analyze My Writing",
    type="primary",
    use_container_width=True
)

if analyze_button:
    if not text.strip():
        st.warning("Please enter some text before analyzing.")
    else:
        result = analyze_text(text)

        if result["word_count"] < 10:
            st.warning(
                "This is a very short sample. Some analysis results "
                "may be less meaningful."
            )

        st.divider()
        st.header("Your Writing Report")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Words", result["word_count"])
        col2.metric("Sentences", result["sentence_count"])
        col3.metric("Unique Words", result["unique_words"])
        col4.metric(
            "Vocabulary Variety",
            f"{result['lexical_diversity']:.1%}"
        )

        st.subheader("1. Sentence Structure")

        col1, col2 = st.columns(2)

        col1.metric(
            "Average Sentence Length",
            f"{result['average_sentence_length']:.1f} words"
        )

        col2.metric(
            "Sentence Length Variation",
            f"{result['sentence_variation']:.1f}"
        )

        st.caption(
            "Sentence variation describes how much sentence lengths "
            "differ from one another. It is not a quality score."
        )

        st.subheader("2. Readability")

        score = result["readability_score"]

        if score is not None:
            col1, col2 = st.columns(2)
            col1.metric("Flesch Reading Ease", f"{score:.1f}/100")
            col2.metric(
                "Reading Level",
                result["readability_label"]
            )

            st.caption(
                "This is an approximate readability estimate. "
                "It does not measure intelligence or writing quality."
            )
        else:
            st.info("Not enough text to calculate readability.")

        st.subheader("3. Repeated Words")

        repeated = result["repeated_words"]

        if repeated:
            repeated_df = pd.DataFrame(
                list(repeated.items()),
                columns=["Word", "Occurrences"]
            )
            st.dataframe(
                repeated_df,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.success("No frequent repeated content words found.")

        st.subheader("4. Repeated Sentence Openings")

        openings = result["repeated_openings"]

        if openings:
            for word, count in openings.items():
                st.write(f"• **{word}** begins {count} sentences.")
        else:
            st.success("No repeated sentence openings detected.")

        st.subheader("5. Transition Words")

        transitions = result["transitions"]

        if transitions:
            for phrase, count in transitions.items():
                st.write(f"• **{phrase}**: {count} occurrence(s)")
        else:
            st.write("No listed transition phrases were detected.")

        st.subheader("6. Possible Passive-Voice Patterns")

        passive = result["passive_patterns"]

        if passive:
            st.write(
                f"Found {len(passive)} possible passive-voice "
                "pattern(s):"
            )
            for phrase in passive:
                st.write(f"• {phrase}")
            st.caption(
                "This is a simple pattern check. It can produce "
                "incorrect results, so review the sentence yourself."
            )
        else:
            st.write("No possible passive-voice patterns detected.")

        st.subheader("7. Sentence-by-Sentence Analysis")

        report_df = pd.DataFrame(result["sentence_report"])

        st.dataframe(
            report_df,
            use_container_width=True,
            hide_index=True
        )

        csv = report_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Sentence Report (CSV)",
            data=csv,
            file_name="verity_sentence_report.csv",
            mime="text/csv"
        )

        st.divider()

        st.info(
            "VERITY provides descriptive writing analysis. "
            "It does not prove whether a text was written by a human "
            "or generated by AI, and it does not perform a plagiarism "
            "database search."
        )

else:
    st.info(
        "Enter your writing above and click **Analyze My Writing** "
        "to generate your report."
    )

st.divider()

st.caption("VERITY | Writing Intelligence & Analysis")
st.caption("An independent writing analysis project.")
