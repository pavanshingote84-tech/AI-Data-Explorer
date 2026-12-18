import streamlit as st

from core.chat_history import (
    list_conversations,
    get_conversation_messages,
    delete_conversation,
    clear_chat_history,
    get_chat_history_stats,
)


def render_chat_history():
    st.markdown("## 🕘 Chat History")
    st.caption(
        "Search, review and manage your saved conversations from Chat With Data."
    )

    stats = get_chat_history_stats()
    c1, c2 = st.columns(2)
    c1.metric("Saved Conversations", f"{stats['conversations']:,}")
    c2.metric("Saved Messages", f"{stats['messages']:,}")

    all_conversations = list_conversations()
    datasets = sorted({item["dataset_name"] for item in all_conversations})

    col_search, col_dataset = st.columns([2, 1])
    with col_search:
        search_text = st.text_input(
            "Search conversations",
            placeholder="Search questions or answers...",
            key="chat_history_search",
        )
    with col_dataset:
        dataset_filter = st.selectbox(
            "Filter by Dataset",
            ["All"] + datasets,
            key="chat_history_dataset_filter",
        )

    conversations = list_conversations(search_text, dataset_filter)

    st.markdown("### Saved Conversations")
    if not conversations:
        st.info(
            "No saved conversations found. Ask a question in Chat With Data "
            "to create your first saved conversation."
        )
        return

    st.caption(f"{len(conversations):,} conversation(s) found.")

    for item in conversations:
        conversation_id = item["conversation_id"]
        title = (item.get("last_question") or "Conversation").strip()
        if len(title) > 90:
            title = title[:87] + "..."

        with st.expander(
            f"💬 {title}  |  {item['dataset_name']}  |  "
            f"{item['message_count']} messages"
        ):
            st.caption(
                f"Started: {item['started_at']}  ·  "
                f"Last updated: {item['updated_at']}"
            )

            messages = get_conversation_messages(conversation_id)
            for message in messages:
                label = "You" if message["role"] == "user" else "AI Data Explorer"
                with st.chat_message(message["role"]):
                    st.markdown(f"**{label}**")
                    st.markdown(message["content"])
                    st.caption(message["created_at"])

            if st.button(
                "🗑️ Delete This Conversation",
                key=f"delete_chat_{conversation_id}",
                type="secondary",
            ):
                delete_conversation(conversation_id)
                st.success("Conversation deleted.")
                st.rerun()

    st.divider()
    with st.expander("⚠️ Clear All Chat History"):
        st.warning(
            "This permanently deletes every saved Chat With Data conversation."
        )
        confirm = st.checkbox(
            "I understand. Delete all saved conversations.",
            key="confirm_clear_all_chat_history",
        )
        if st.button(
            "Clear All History",
            disabled=not confirm,
            type="primary",
            key="clear_all_chat_history_button",
        ):
            clear_chat_history()
            st.session_state["confirm_clear_all_chat_history"] = False
            st.success("All chat history has been deleted.")
            st.rerun()
