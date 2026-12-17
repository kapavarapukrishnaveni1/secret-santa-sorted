import streamlit as st
import random
import os
from strands import Agent
from strands.models.gemini import GeminiModel

st.set_page_config(page_title="Secret Santa, Sorted", page_icon="🎁", layout="centered")

st.title("🎁 Secret Santa, Sorted")
st.caption("Fair, constraint-safe gift exchange draws with AI gift recommendations powered by **AWS Strands Agents**.")

# Initialize session state
if "assignments" not in st.session_state:
    st.session_state.assignments = {}
if "dropped" not in st.session_state:
    st.session_state.dropped = []

# Sidebar: Setup Exchange + Gemini API Key
with st.sidebar:
    st.header("🔑 AWS Strands Agent Setup")
    api_key = st.text_input(
        "Gemini API Key (for Strands Agent)",
        type="password",
        help="Get a free key from Google AI Studio (aistudio.google.com)."
    )
    st.divider()
    st.header("🎄 Setup Exchange")
    budget = st.number_input("Gift Budget (₹)", min_value=100, value=500, step=50)
    names_raw = st.text_area(
        "Participants (one per line)",
        value="Aarav\nDiya\nRohan\nMeera\nKarthik"
    )
    off_limits_raw = st.text_area(
        "Off-limit pairs (format: Name1,Name2)",
        value="Aarav,Diya",
        help="People who should NOT be matched with each other."
    )
    wishlists_raw = st.text_area(
        "Wishlists (format: Name: item1, item2)",
        value="Aarav: coffee mug, socks\nDiya: scented candle, book\nRohan: phone stand, hoodie\nMeera: desk plant, chocolates\nKarthik: journal, headphones"
    )

# Parse active participants (excluding dropouts)
names = [n.strip() for n in names_raw.splitlines() if n.strip() and n.strip() not in st.session_state.dropped]

# Parse off-limit pairs
forbidden = set()
for line in off_limits_raw.splitlines():
    if "," in line:
        a, b = [x.strip() for x in line.split(",", 1)]
        forbidden.add((a, b))
        forbidden.add((b, a))

# Parse wishlists
wishlists = {}
for line in wishlists_raw.splitlines():
    if ":" in line:
        name, items = line.split(":", 1)
        wishlists[name.strip()] = items.strip()

def solve_draw(people, blocked):
    """Find a valid Secret Santa assignment respecting self-exclusion and blocked pairs."""
    if len(people) < 2:
        return None
    for _ in range(1000):
        receivers = people[:]
        random.shuffle(receivers)
        if all(g != r and (g, r) not in blocked for g, r in zip(people, receivers)):
            return dict(zip(people, receivers))
    return None

def get_strands_gift_ideas(match_name, wishlist, budget_inr, key):
    """Use AWS Strands Agents SDK to generate tailored gift ideas under the budget."""
    model = GeminiModel(
        client_args={"api_key": key},
        model_id="gemini-3.5-flash-lite",
    )
    agent = Agent(
        model=model,
        system_prompt=(
            "You are a thoughtful Secret Santa gift advisor for friends in India. "
            "Suggest 3 specific, practical gift ideas strictly within the given INR (₹) budget. "
            "Keep each bullet short, crisp, and fun with an estimated price in ₹."
        ),
    )
    prompt = f"Recipient: {match_name}\nWishlist clues: {wishlist}\nMax Budget: ₹{budget_inr}"
    result = agent(prompt)
    return str(result)

# Show active blocked pairs
if forbidden:
    unique_pairs = sorted({tuple(sorted(p)) for p in forbidden})
    st.info("**Blocked (Off-limit) Pairs:** " + ", ".join(f"{a} ↔ {b}" for a, b in unique_pairs))

# 1. Run Draw
if st.button("🎄 Run Secret Santa Draw", type="primary"):
    st.session_state.dropped = []
    active_names = [n.strip() for n in names_raw.splitlines() if n.strip()]
    result = solve_draw(active_names, forbidden)
    if result:
        st.session_state.assignments = result
        st.success(f"✅ Valid draw generated for {len(active_names)} participants (Budget: ₹{budget})!")
    else:
        st.error("No valid draw possible with the current off-limit rules. Try removing a restriction.")

# 2. Private Reveal + AWS Strands Agent Gift Advisor
if st.session_state.assignments:
    st.divider()
    st.subheader("🔒 Private Match Reveal")
    viewer = st.selectbox("Select your name to view ONLY your match:", list(st.session_state.assignments.keys()))

    if st.button("Reveal My Match & Get AI Gift Ideas"):
        match = st.session_state.assignments[viewer]
        wishlist_text = wishlists.get(match, "No wishlist added yet.")
        st.success(f"**{viewer}**, you are Secret Santa for **{match}**! (Budget: ₹{budget})")
        st.write(f"**{match}'s Wishlist:** {wishlist_text}")

        st.markdown("#### 🤖 AWS Strands Agent Gift Advisor")
        if api_key:
            with st.spinner("AWS Strands Agent is finding gift ideas..."):
                try:
                    ideas = get_strands_gift_ideas(match, wishlist_text, budget, api_key)
                    st.markdown(ideas)
                except Exception as e:
                    st.error(f"Agent error: {e}")
        else:
            st.warning("Paste your free Gemini API key in the sidebar to run the live AWS Strands Agent!")

    # 3. Handle Late Dropout (Zero-Spoiler Patch)
    st.divider()
    st.subheader("🚨 Handle a Late Dropout")
    dropout_person = st.selectbox(
        "Who dropped out?",
        list(st.session_state.assignments.keys()),
        key="drop_select"
    )
    if st.button("Remove & Re-pair Safely"):
        current = st.session_state.assignments.copy()
        giver_of_dropout = next((g for g, r in current.items() if r == dropout_person), None)
        receiver_of_dropout = current.get(dropout_person)

        del current[dropout_person]
        st.session_state.dropped.append(dropout_person)

        if (
            giver_of_dropout
            and receiver_of_dropout
            and giver_of_dropout != receiver_of_dropout
            and (giver_of_dropout, receiver_of_dropout) not in forbidden
        ):
            current[giver_of_dropout] = receiver_of_dropout
            st.session_state.assignments = current
            st.warning(
                f"Removed **{dropout_person}** and cleanly patched the chain! "
                "Only the affected giver was reassigned—zero spoilers for anyone else."
            )
        else:
            new_draw = solve_draw(list(current.keys()), forbidden)
            if new_draw:
                st.session_state.assignments = new_draw
                st.warning(
                    f"Removed **{dropout_person}** and safely re-ran a fresh constraint-safe draw "
                    "(since the direct patch hit an off-limit rule)."
                )
            else:
                st.error("Not enough participants or too many restrictions left to form a valid draw.")