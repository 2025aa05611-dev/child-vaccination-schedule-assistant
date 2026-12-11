"""Browser interface for the Group 148 synthetic vaccination assistant."""
 
from importlib import import_module
 
import streamlit as st
 
VaccineAssistant = import_module("src.05_vaccine_assistant_combined").VaccineAssistant
 
st.set_page_config(page_title="Child vaccination assistant", page_icon="📅")
if "assistant" not in st.session_state:
    st.session_state.assistant = VaccineAssistant()
 
bot = st.session_state.assistant
st.title("Child vaccination assistant")
st.caption(bot.schedule["notice"])
 
message = st.chat_input("Ask about due doses or record a dose")
if message and message.strip():
    bot.reply(message.strip())
 
if not bot.session.transcript:
    with st.chat_message("assistant"):
        st.write("Start with a fictional child's name and birth date. For example, “My child is Asha, born 2025-01-01”.")
for turn in bot.session.transcript:
    st.chat_message("user").text(turn["user"])
    st.chat_message("assistant").text(turn["assistant"])
 
if bot.session.pending:
    confirm, cancel = st.columns(2)
    if confirm.button("Confirm dose", type="primary"):
        bot.reply("yes")
        st.rerun()
    if cancel.button("Cancel change"):
        bot.reply("no")
        st.rerun()
 
record = bot.summary()
with st.sidebar:
    st.header("Session record")
    st.text(record["child"] or "Unnamed child")
    if record["birth_date"]:
        st.caption(f"Born {record['birth_date']}")
    st.divider()
    st.subheader("Recorded doses")
    if record["recorded_doses"]:
        st.table(record["recorded_doses"])
    else:
        st.caption("No doses recorded.")
    if record["birth_date"]:
        st.subheader("Due in sample schedule")
        for dose in record["currently_due"]:
            st.text(dose)
        if not record["currently_due"]:
            st.caption("No doses currently due.")
    st.divider()
    if st.button("Simulate service outage (demo)"):
        bot.service.fail_next_write = True
    if bot.service.fail_next_write:
        st.caption("Next save will fail once. Confirm, then retry.")
    if st.button("Start new session"):
        st.session_state.assistant = VaccineAssistant()
        st.rerun()
 