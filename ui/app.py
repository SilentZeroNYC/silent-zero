import streamlit as st
import requests

API = "http://localhost:8000"

st.set_page_config(page_title="Silent Zero", page_icon="🛡️", layout="wide")
st.title("🛡️ Silent Zero — IAM Operations")
st.caption("Identity defense platform · detection → ticket → investigation → closure")


# ---------- Sidebar ----------
with st.sidebar:
    st.header("Controls")
    if st.button("▶ Run detections", use_container_width=True, type="primary"):
        try:
            r = requests.post(f"{API}/detections/run", timeout=30)
            if r.status_code == 200:
                res = r.json()
                st.success(f"{res['provider']}: scanned {res['scanned']}, opened {res['opened']}")
            else:
                st.error(f"HTTP {r.status_code}: {r.text[:200]}")
        except requests.exceptions.ConnectionError:
            st.error("Cannot reach API at localhost:8000 — is it running?")

    st.divider()
    status_filter = st.selectbox(
        "Filter by status",
        options=["all", "open", "investigating", "closed"],
        index=0,
    )

    st.divider()
    st.caption("API: " + API)


# ---------- Fetch tickets ----------
def fetch_tickets():
    params = {} if status_filter == "all" else {"status": status_filter}
    try:
        r = requests.get(f"{API}/tickets", params=params, timeout=10)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        st.error("Cannot reach API at localhost:8000 — is it running? (`docker compose ps`)")
        return []
    except Exception as e:
        st.error(f"Failed to load tickets: {e}")
        return []


tickets = fetch_tickets()


# ---------- Metrics ----------
if tickets is not None:
    open_count = sum(1 for t in tickets if t["status"] == "open")
    inv_count = sum(1 for t in tickets if t["status"] == "investigating")
    closed_count = sum(1 for t in tickets if t["status"] == "closed")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total tickets", len(tickets))
    c2.metric("Open", open_count)
    c3.metric("Investigating", inv_count)
    c4.metric("Closed", closed_count)


# ---------- Ticket list ----------
st.subheader(f"Tickets ({status_filter})")

if not tickets:
    st.info("No tickets. Click **Run detections** in the sidebar to populate the queue.")
else:
    for t in tickets:
        badge = {
            "open": "🔴",
            "investigating": "🟡",
            "closed": "🟢",
        }.get(t["status"], "⚪")

        with st.expander(
            f"{badge} [{t['type']}] {t['name']}  ·  {t['status']}  ·  {t['provider']}",
            expanded=(t["status"] == "open"),
        ):
            col_left, col_right = st.columns([3, 1])

            with col_left:
                st.write(f"**Summary:** {t['summary']}")
                st.write(f"**Identity ID:** `{t['identity']}`")
                st.write(f"**Detected:** {t['created_at']}")
                st.write(f"**Ticket ID:** `{t['id']}`")

            with col_right:
                if t["status"] == "open":
                    if st.button("🔍 Investigate", key=f"inv-{t['id']}", use_container_width=True):
                        requests.post(f"{API}/tickets/{t['id']}/investigate", timeout=10)
                        st.rerun()
                elif t["status"] == "investigating":
                    if st.button("✅ Close", key=f"close-{t['id']}", use_container_width=True):
                        requests.post(f"{API}/tickets/{t['id']}/close", timeout=10)
                        st.rerun()
                    if st.button("↩ Reopen", key=f"reopen-{t['id']}", use_container_width=True):
                        # Reopen = open a status change; no dedicated endpoint, call investigate→ no-op
                        st.caption("Already investigating")
                else:
                    st.caption("Closed")


# ---------- Auto-refresh hint ----------
st.divider()
st.caption("Actions: 🔴 open → 🔍 Investigate → 🟡 investigating → ✅ Close → 🟢 closed")
