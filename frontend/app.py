import os
import uuid
import requests
import pandas as pd
import streamlit as st
import plotly.express as px

API = os.getenv("TE_API_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(page_title="TE AI Support Operations", page_icon="📡", layout="wide")

for key, default in {
    "token": "",
    "session_id": str(uuid.uuid4()),
    "messages": [],
    "last_analysis": None,
    "last_user_message": "",
    "last_ticket": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

st.title("📡 TE AI Customer Support")
st.caption("Customer chatbot • AI routing • RAG • ticket lifecycle • agent operations")

with st.sidebar:
    st.header("Authentication")
    username = st.text_input("Username", value="admin")
    password = st.text_input("Password", type="password", value="Admin123!")
    if st.button("Login", type="primary"):
        try:
            r = requests.post(
                f"{API}/auth/token",
                data={"username": username, "password": password},
                timeout=10,
            )
            if r.ok:
                st.session_state.token = r.json()["access_token"]
                st.success("Logged in")
                st.rerun()
            else:
                st.error(f"Login failed: {r.text}")
        except requests.RequestException as exc:
            st.error(f"Cannot reach backend: {exc}")

    if st.session_state.token and st.button("Logout"):
        st.session_state.token = ""
        st.rerun()

    page = st.radio("Page", ["Customer Chat", "Operations Dashboard", "Tickets"])

headers = {"Authorization": f"Bearer {st.session_state.token}"} if st.session_state.token else {}

if page == "Customer Chat":
    st.subheader("Customer Support Assistant")

    if not st.session_state.token:
        st.info("Please log in from the sidebar before using the chatbot.")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])
            if message.get("meta"):
                st.caption(message["meta"])

    prompt = st.chat_input(
        "Describe your problem in Arabic, English, or Franco-Arabic…",
        disabled=not bool(st.session_state.token),
    )

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.last_user_message = prompt
        st.session_state.last_analysis = None
        st.session_state.last_ticket = None

        try:
            r = requests.post(
                f"{API}/chat",
                headers=headers,
                json={"session_id": st.session_state.session_id, "message": prompt},
                timeout=90,
            )
            if r.ok:
                data = r.json()
                st.session_state.last_analysis = data
                meta = (
                    f"Category: {data['category']} • "
                    f"Confidence: {data['confidence']:.1%} • "
                    f"Priority: {data['priority']} • "
                    f"Escalation: {'Yes' if data['escalate'] else 'No'}"
                )
                st.session_state.messages.append(
                    {"role": "assistant", "content": data["response"], "meta": meta}
                )
                st.rerun()
            else:
                st.error(f"Chat request failed ({r.status_code}): {r.text}")
        except requests.RequestException as exc:
            st.error(f"Cannot reach backend: {exc}")

    if st.session_state.last_analysis and st.session_state.last_user_message:
        st.divider()
        st.subheader("🎫 Create Support Ticket")
        analysis = st.session_state.last_analysis

        c1, c2 = st.columns(2)
        with c1:
            customer_name = st.text_input("Customer name", key="ticket_customer_name")
        with c2:
            customer_phone = st.text_input(
                "Customer phone",
                value=analysis.get("customer_info", {}).get("phone", ""),
                key="ticket_customer_phone",
            )

        st.info(
            f"AI category: **{analysis['category']}**  |  "
            f"Confidence: **{analysis['confidence']:.1%}**  |  "
            f"Priority: **{analysis['priority']}**"
        )
        st.caption(f"Complaint: {st.session_state.last_user_message}")

        if st.button("🎫 Create Support Ticket", type="primary", key="create_ticket"):
            try:
                r = requests.post(
                    f"{API}/tickets",
                    headers=headers,
                    json={
                        "session_id": st.session_state.session_id,
                        "message": st.session_state.last_user_message,
                        "customer_name": customer_name,
                        "customer_phone": customer_phone,
                    },
                    timeout=90,
                )
                if r.ok:
                    ticket = r.json()
                    st.session_state.last_ticket = ticket
                    st.success(
                        f"Ticket created successfully! Ticket ID: **{ticket['ticket_id']}**"
                    )
                else:
                    st.error(f"Ticket creation failed ({r.status_code}): {r.text}")
            except requests.RequestException as exc:
                st.error(f"Cannot reach backend: {exc}")

        if st.session_state.last_ticket:
            st.success(
                f"Current ticket: **{st.session_state.last_ticket['ticket_id']}** "
                f"• Status: {st.session_state.last_ticket['status']}"
            )

elif page == "Operations Dashboard":
    st.subheader("Operations Dashboard")
    if not st.session_state.token:
        st.warning("Login required.")
    else:
        try:
            a = requests.get(f"{API}/analytics", headers=headers, timeout=15)
            if a.ok:
                data = a.json()
                cols = st.columns(5)
                cols[0].metric("Tickets", data["total_tickets"])
                cols[1].metric("Open", data["open_tickets"])
                cols[2].metric("Escalated", data["escalated"])
                cols[3].metric("Resolved / Closed", data["resolved_or_closed"])
                cols[4].metric("Resolution Rate", f"{data['resolution_rate']:.1%}")
            else:
                st.error(f"Analytics failed ({a.status_code}): {a.text}")

            t = requests.get(f"{API}/tickets", headers=headers, timeout=15)
            if t.ok and t.json():
                df = pd.DataFrame(t.json())
                c1, c2 = st.columns(2)
                with c1:
                    counts = df["category"].value_counts().rename_axis("category").reset_index(name="count")
                    fig = px.bar(counts, x="count", y="category", orientation="h", title="Tickets by Category")
                    st.plotly_chart(fig, use_container_width=True)
                with c2:
                    fig = px.pie(df, names="priority", title="Priority Distribution")
                    st.plotly_chart(fig, use_container_width=True)
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.info("No tickets have been created yet.")
        except requests.RequestException as exc:
            st.error(f"Cannot reach backend: {exc}")

else:
    st.subheader("🎫 Ticket Explorer")
    if not st.session_state.token:
        st.warning("Login required.")
    else:
        try:
            r = requests.get(f"{API}/tickets", headers=headers, timeout=15)
            if r.ok:
                data = r.json()
                if data:
                    df = pd.DataFrame(data)
                    st.dataframe(df, use_container_width=True, hide_index=True)
                    st.download_button(
                        "Export tickets CSV",
                        df.to_csv(index=False),
                        "tickets.csv",
                        "text/csv",
                    )
                else:
                    st.info("No tickets have been created yet.")
            else:
                st.error(f"Ticket lookup failed ({r.status_code}): {r.text}")
        except requests.RequestException as exc:
            st.error(f"Cannot reach backend: {exc}")
