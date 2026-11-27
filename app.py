"""XYZ Shipping Assistant - web app.

Run it with:   streamlit run app.py
"""
import streamlit as st

from find_warehouse import find_warehouse
import pricing

MARKUP = 0.20  # XYZ wants to charge 20% over what FedEx bills

st.set_page_config(page_title="XYZ Shipping Assistant", page_icon="📦", layout="centered")

st.title("📦 XYZ Shipping Assistant")
st.caption("Enter where the order is going and what is in the box. "
           "The app tells you which warehouse should ship it and what to charge the customer.")

# ---------------------------------------------------------------- inputs
with st.form("order"):
    st.subheader("1. Where is it going?")
    c1, c2 = st.columns([2, 1])
    zip_code = c1.text_input("Destination ZIP code", placeholder="e.g. 98445", max_chars=10)
    residential = c2.radio("Delivery to", ["Business", "Home"], horizontal=False) == "Home"

    st.subheader("2. How is it shipping?")
    c1, c2 = st.columns(2)
    service = c1.selectbox("FedEx service (chosen by the customer)", pricing.SERVICES)
    item = c2.text_input("Item code (optional)", placeholder="e.g. ULTIMATE-60")

    st.subheader("3. What is the box?")
    c1, c2, c3, c4 = st.columns(4)
    weight = c1.number_input("Weight (lb)", min_value=0.1, value=5.0, step=0.5)
    length = c2.number_input("Length (in)", min_value=1.0, value=36.0, step=1.0)
    width = c3.number_input("Width (in)", min_value=1.0, value=8.0, step=1.0)
    height = c4.number_input("Height (in)", min_value=1.0, value=8.0, step=1.0)

    submitted = st.form_submit_button("Get warehouse and price", type="primary", use_container_width=True)

# ---------------------------------------------------------------- results
if submitted:
    try:
        wh = find_warehouse(zip_code)
    except ValueError:
        st.error("Please enter a valid 5-digit US ZIP code (for example 98445).")
        st.stop()

    warehouse = wh["warehouse"]
    zone = wh["zone_from_san_antonio"] if warehouse == "San Antonio" else wh["zone_from_fullerton"]
    bw = pricing.billable_weight(weight, length, width, height)
    fedex_cost = pricing.predict_charge(
        ship_to_zip=wh["zip"], warehouse=warehouse, zone=zone, service=service, item=item.strip(),
        weight_lb=weight, length_in=length, width_in=width, height_in=height, residential=residential)
    customer_price = round(fedex_cost * (1 + MARKUP), 2)

    st.divider()
    st.markdown(f"#### Shipping to **{wh['city']}, {wh['state']} {wh['zip']}**")

    if pricing.IS_PLACEHOLDER:
        st.warning("Demo price: the pricing model is not connected yet, so the dollar amounts below are not real.")

    c1, c2, c3 = st.columns(3)
    c1.metric("Ship from", warehouse)
    c2.metric("Expected FedEx cost", f"${fedex_cost:,.2f}")
    c3.metric("Charge the customer", f"${customer_price:,.2f}", help="FedEx cost + 20% markup")

    # Why this warehouse
    na = lambda z: "n/a" if z is None else z
    other = "Fullerton" if warehouse == "San Antonio" else "San Antonio"
    zs, zf = wh["zone_from_san_antonio"], wh["zone_from_fullerton"]
    if zs is not None and zf is not None and zs != zf:
        reason = f"{warehouse} is in a lower FedEx zone, so it costs less to ship from there."
    else:
        reason = f"Both warehouses are in the same FedEx zone, so {warehouse} wins because it is closer."
    st.info(f"**Why {warehouse}?** {reason}")

    st.markdown("**Comparison of the two warehouses**")
    st.table({
        "Warehouse": ["San Antonio, TX", "Fullerton, CA"],
        "Distance (miles)": [f"{wh['miles_from_san_antonio']:,.0f}", f"{wh['miles_from_fullerton']:,.0f}"],
        "FedEx zone": [na(zs), na(zf)],
        "Recommended": ["✅" if warehouse == "San Antonio" else "", "✅" if warehouse == "Fullerton" else ""],
    })

    with st.expander("Package details used for the price"):
        dim = length * width * height / pricing.DIM_DIVISOR
        st.write(f"- Actual weight: **{weight:g} lb**")
        st.write(f"- Size-based (dimensional) weight: {length:g} × {width:g} × {height:g} ÷ 194 = **{dim:.1f} lb**")
        st.write(f"- FedEx bills the larger, rounded up: **{bw} lb**")
        st.write(f"- Service: **{service}**, delivery to a **{'home' if residential else 'business'}**")
        st.write(f"- FedEx zone from {warehouse}: **{na(zone)}**")

st.caption("XYZ shipping project · Warehouse choice: lowest FedEx zone, ties go to the closer warehouse.")
