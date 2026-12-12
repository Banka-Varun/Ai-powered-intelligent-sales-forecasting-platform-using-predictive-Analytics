import os
import streamlit as st

from frontend.components.api import call, ApiError

GOOGLE_AUTH_URL = os.getenv(
    "SALES_GOOGLE_AUTH_URL",
    "http://localhost:8000/api/auth/google/start",
)


def render_google_signin():
    st.markdown("""
    <div style="display:flex;align-items:center;
                gap:14px;margin:16px 0;">
        <div style="flex:1;border-top:1px solid;
                    opacity:0.2;"></div>
        <span style="font-size:13px;opacity:0.7;">OR</span>
        <div style="flex:1;border-top:1px solid;
                    opacity:0.2;"></div>
    </div>
    """, unsafe_allow_html=True)


    st.markdown("""
    <style>

    [data-testid="stLinkButton"] a {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        gap: 8px !important;
    }

    [data-testid="stLinkButton"] a > div {
        flex: 0 1 auto !important;
        width: auto !important;
    }

    [data-testid="stLinkButton"] a::before {
        content: "";
        display: inline-block;
        width: 20px;
        height: 20px;
        flex-shrink: 0;
        background: url("https://www.gstatic.com/firebasejs/ui/2.0.0/images/auth/google.svg")
                    center / contain no-repeat;
    }
    </style>
    """, unsafe_allow_html=True)

    st.link_button(
        "Continue with Google",
        GOOGLE_AUTH_URL,
        use_container_width=True,
    )




def handle_google_signin():
    status = st.query_params.get("google_status")

    if not status:
        return

    del st.query_params["google_status"]

    if status == "approved":
        handoff = st.context.cookies.get(
            "salesgenie_google_handoff"
        )

        if not handoff:
            st.error("Sign-in expired. Please try again.")
            return

        try:
            result = call(
                "POST",
                "/api/auth/google/exchange",
                json={"handoff": handoff},
            )
        except ApiError:
            st.error("Google sign-in failed. Please try again.")
            return

        st.session_state["salesgenie_token"] = result["access_token"]
        st.rerun()

    elif status == "pending":
        st.warning("Your access request is pending approval.")
        st.info(
            "Please wait for administrator approval "
            "before accessing SalesGenie AI."
        )

    elif status == "rejected":
        st.error("Your access request has been rejected.")

    elif status == "revoked":
        st.error("Your access has been revoked.")

    elif status == "cancelled":
        st.info("Google sign-in was cancelled.")

    else:
        st.error("Google authentication failed. Please try again.")
