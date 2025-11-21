# dashboard/app.py

import streamlit as st
import requests

BACKEND_URL = "http://127.0.0.1:8000"


def get_items():
    resp = requests.get(f"{BACKEND_URL}/items")
    resp.raise_for_status()
    return resp.json()


def get_recommendations(user_id: str, context: str, top_k: int = 5):
    payload = {
        "user_id": user_id,
        "context": context,
        "top_k": top_k,
    }
    resp = requests.post(f"{BACKEND_URL}/recommend", json=payload)
    resp.raise_for_status()
    return resp.json()


def send_feedback(user_id: str, item_id: str, reward: float):
    payload = {
        "user_id": user_id,
        "item_id": item_id,
        "reward": reward,
    }
    resp = requests.post(f"{BACKEND_URL}/feedback", json=payload)
    resp.raise_for_status()
    return resp.json()


def track_event(user_id: str, item_id: str, event_type: str):
    payload = {
        "user_id": user_id,
        "item_id": item_id,
        "event_type": event_type,
    }
    resp = requests.post(f"{BACKEND_URL}/event", json=payload)
    resp.raise_for_status()
    return resp.json()


def main():
    st.title("🎯 Self-Learning Recommendation Engine Demo")

    st.sidebar.header("User & Settings")
    user_id = st.sidebar.text_input("User ID", value="user_1")
    context = st.sidebar.text_area("Context / Mood / Query", value="I want a sci-fi movie")
    top_k = st.sidebar.slider("Number of recommendations", 1, 10, 5)

    st.sidebar.markdown("---")
    if st.sidebar.button("Load Items"):
        items = get_items()
        st.session_state["items"] = items

    if "items" not in st.session_state:
        st.session_state["items"] = get_items()

    st.subheader("Available Items")
    for item in st.session_state["items"]:
        st.markdown(f"**{item['title']}** ({item['category']})")
        st.caption(item["description"])

    st.markdown("---")
    if st.button("Get Recommendations"):
        recs = get_recommendations(user_id, context, top_k)
        st.session_state["recs"] = recs

    if "recs" in st.session_state:
        st.subheader(f"Recommendations for `{st.session_state['recs']['user_id']}`")
        for rec in st.session_state["recs"]["recommendations"]:
            item = rec["item"]
            st.markdown(f"### {item['title']} ({item['category']})")
            st.write(item["description"])
            st.write(f"**Score:** {rec['score']:.3f}")
            st.info(f"🧠 Why recommended: {rec['explanation']}")

            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("👍 Like", key=f"like_{item['item_id']}"):
                    send_feedback(user_id, item["item_id"], reward=1.0)
                    track_event(user_id, item["item_id"], "like")
                    st.success("Feedback: liked")
            with col2:
                if st.button("👎 Dislike", key=f"dislike_{item['item_id']}"):
                    send_feedback(user_id, item["item_id"], reward=-1.0)
                    track_event(user_id, item["item_id"], "dislike")
                    st.warning("Feedback: disliked")
            with col3:
                if st.button("👁 View", key=f"view_{item['item_id']}"):
                    track_event(user_id, item["item_id"], "view")
                    st.info("Event: view recorded")


if __name__ == "__main__":
    main()
