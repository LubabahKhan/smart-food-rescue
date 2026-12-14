
import streamlit as st
import pandas as pd
import os
from datetime import date

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Smart Food Rescue",
    page_icon="🍃",
    layout="wide"
)

# LOAD FOOD DATA
folder = os.path.dirname(os.path.abspath(__file__))
filename = os.path.join(folder, "food_data.csv")

st.sidebar.title("🍃 SMART FOOD RESCUE")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Daily Records",
        "Manage Records",
        "Product Analysis",
        "Waste Analysis",
        "Smart Recommendations",
        "Surplus Management"
    ]
)

if os.path.exists(filename):
    try:
        df = pd.read_csv(filename)
    except Exception:
        df = pd.DataFrame()
else:
    df = pd.DataFrame()

# MAIN DASHBOARD
st.title("🍃 SMART FOOD RESCUE")
st.caption("A smarter way to understand and reduce food waste.")

if page == "Dashboard":

    st.subheader("Business Overview")

    if not df.empty and "Prepared" in df.columns:
        prepared = pd.to_numeric(df["Prepared"], errors="coerce").sum()
        sold = pd.to_numeric(df["Sold"], errors="coerce").sum()
        unsold = pd.to_numeric(df["Unsold"], errors="coerce").sum()
        cost = pd.to_numeric(
            df["Unsold Production Cost"], errors="coerce"
        ).sum()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Prepared", int(prepared))
        col2.metric("Total Sold", int(sold))
        col3.metric("Total Unsold", int(unsold))
        col4.metric("Unsold Production Cost", f"₹{cost:,.2f}")

        st.subheader("Recent Food Records")
        st.dataframe(df.tail(10), use_container_width=True)

    else:
        st.info("No food records available yet.")


elif page == "Daily Records":

    st.subheader("📝 Daily Food Records")
    st.write("Enter your daily food production and sales information.")

    with st.form("daily_record_form"):

        record_date = st.date_input("Date", value=date.today())

        product = st.text_input("Product Name")

        prepared = st.number_input(
            "Quantity Prepared",
            min_value=1,
            step=1
        )

        sold = st.number_input(
            "Quantity Sold",
            min_value=0,
            step=1
        )

        cost = st.number_input(
            "Cost Per Item (₹)",
            min_value=0.0,
            step=0.5
        )

        submitted = st.form_submit_button("Save Food Record")


    if submitted:

        if not product.strip():
            st.error("Please enter a product name.")

        elif sold > prepared:
            st.error("Sold quantity cannot exceed prepared quantity.")

        else:
            product = product.strip().title()
            date_text = record_date.strftime("%d-%m-%Y")

            duplicate_found = False

            if not df.empty and "Date" in df.columns and "Product" in df.columns:

                duplicate_found = (
                    (df["Date"].astype(str).str.strip() == date_text) &
                    (df["Product"].astype(str).str.strip().str.lower() == product.lower())
                ).any()

            if duplicate_found:
                st.warning(
                    "A record for this product and date already exists!"
                )

            else:
                unsold = prepared - sold
                waste_percentage = (unsold / prepared) * 100
                unsold_cost = unsold * cost

                import csv

                with open(filename, "a", newline="") as file:
                    writer = csv.writer(file)

                    writer.writerow([
                        date_text,
                        product,
                        prepared,
                        sold,
                        unsold,
                        round(waste_percentage, 2),
                        round(unsold_cost, 2)
                    ])

                st.success("Food record saved successfully!")
                st.rerun()




elif page == "Manage Records":

    st.subheader("🗂️ Manage Food Records")

    if df.empty:
        st.info("No food records available.")

    else:
        records = df.reset_index(drop=True)

        selected_index = st.selectbox(
            "Select a record",
            options=records.index.tolist(),
            format_func=lambda i: (
                f"{i + 1}. {records.loc[i, 'Date']} - "
                f"{records.loc[i, 'Product']}"
            )
        )

        selected_record = records.loc[selected_index]

        st.subheader("✏️ Edit Selected Record")

        with st.form("edit_record_form"):

            new_date = st.date_input(
                "Date",
                value=pd.to_datetime(
                    selected_record["Date"],
                    dayfirst=True
                ).date()
            )

            new_product = st.text_input(
                "Product Name",
                value=str(selected_record["Product"])
            )

            new_prepared = st.number_input(
                "Quantity Prepared",
                min_value=1,
                value=int(selected_record["Prepared"])
            )

            new_sold = st.number_input(
                "Quantity Sold",
                min_value=0,
                value=int(selected_record["Sold"])
            )

            new_cost = st.number_input(
                "Cost Per Item (₹)",
                min_value=0.0,
                value=float(selected_record["Unsold Production Cost"]) /
                max(int(selected_record["Unsold"]), 1)
                if int(selected_record["Unsold"]) > 0 else 0.0
            )

            update_record = st.form_submit_button("Update Record")

        if update_record:

            if not new_product.strip():
                st.error("Please enter a product name.")

            elif new_sold > new_prepared:
                st.error("Sold quantity cannot exceed prepared quantity.")

            else:
                new_unsold = new_prepared - new_sold
                new_waste = (new_unsold / new_prepared) * 100
                new_unsold_cost = new_unsold * new_cost

                records.loc[selected_index, "Date"] = (
                    new_date.strftime("%d-%m-%Y")
                )
                records.loc[selected_index, "Product"] = (
                    new_product.strip().title()
                )
                records.loc[selected_index, "Prepared"] = new_prepared
                records.loc[selected_index, "Sold"] = new_sold
                records.loc[selected_index, "Unsold"] = new_unsold
                records.loc[selected_index, "Waste Percentage"] = round(
                    new_waste, 2
                )
                records.loc[
                    selected_index, "Unsold Production Cost"
                ] = round(new_unsold_cost, 2)

                records.to_csv(filename, index=False)

                st.success("Food record updated successfully!")
                st.rerun()

        st.divider()

        st.subheader("🗑️ Delete Selected Record")

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this record."
        )

        if st.button(
            "Delete Selected Record",
            disabled=not confirm_delete
        ):
            updated_df = records.drop(index=selected_index)
            updated_df.to_csv(filename, index=False)

            st.success("Record deleted successfully!")
            st.rerun()


elif page == "Product Analysis":

    st.subheader("📦 Product-wise Management")
    st.write("Compare the performance of different food products.")

    if df.empty:
        st.info("No food records available yet.")

    else:
        product_data = df.copy()

        numeric_columns = [
            "Prepared",
            "Sold",
            "Unsold",
            "Unsold Production Cost"
        ]

        for column in numeric_columns:
            product_data[column] = pd.to_numeric(
                product_data[column],
                errors="coerce"
            ).fillna(0)

        summary = product_data.groupby("Product").agg(
            Total_Prepared=("Prepared", "sum"),
            Total_Sold=("Sold", "sum"),
            Total_Unsold=("Unsold", "sum"),
            Total_Waste_Cost=("Unsold Production Cost", "sum")
        ).reset_index()

        summary["Waste_Percentage"] = (
            summary["Total_Unsold"] /
            summary["Total_Prepared"].replace(0, 1)
        ) * 100

        summary["Waste_Percentage"] = (
            summary["Waste_Percentage"].round(2)
        )

        st.dataframe(
            summary,
            use_container_width=True,
            hide_index=True
        )

        highest_waste = summary.loc[
            summary["Waste_Percentage"].idxmax()
        ]

        st.metric(
            "Highest Waste Product",
            highest_waste["Product"],
            f'{highest_waste["Waste_Percentage"]:.2f}% waste'
        )


elif page == "Waste Analysis":

    st.subheader("📊 Visual Waste Analysis")
    st.write("Understand food waste through visual reports.")

    if df.empty:
        st.info("No food records available yet.")

    else:
        analysis_df = df.copy()

        for column in [
            "Prepared",
            "Sold",
            "Unsold",
            "Unsold Production Cost"
        ]:
            analysis_df[column] = pd.to_numeric(
                analysis_df[column],
                errors="coerce"
            ).fillna(0)

        # Product-wise waste summary
        product_summary = analysis_df.groupby("Product").agg(
            Unsold=("Unsold", "sum"),
            Waste_Cost=("Unsold Production Cost", "sum"),
            Prepared=("Prepared", "sum")
        )

        product_summary["Waste_Percentage"] = (
            product_summary["Unsold"] /
            product_summary["Prepared"].replace(0, 1)
        ) * 100

        st.subheader("1. Unsold Quantity by Product")
        st.bar_chart(
            product_summary["Unsold"],
            height=300
        )

        st.subheader("2. Financial Loss by Product")
        st.bar_chart(
            product_summary["Waste_Cost"],
            height=300
        )

        st.subheader("3. Food Waste Trend")

        analysis_df["Date"] = pd.to_datetime(
            analysis_df["Date"],
            dayfirst=True,
            errors="coerce"
        )

        date_summary = analysis_df.dropna(
            subset=["Date"]
        ).groupby("Date")["Unsold"].sum().sort_index()

        if not date_summary.empty:
            trend_data = date_summary.rename("Unsold").reset_index()
            trend_data["Date"] = trend_data["Date"].dt.strftime("%d-%m-%Y")

            st.line_chart(
                trend_data,
                x="Date",
                y="Unsold",
                height=300
            )
        else:
            st.info("No valid dates available for trend analysis.")

        st.subheader("Waste Summary")
        st.dataframe(
            product_summary.round(2),
            use_container_width=True
        )

        st.subheader("📥 Download Business Reports")

        records_csv = analysis_df.to_csv(index=False).encode("utf-8")

        summary_csv = product_summary.round(2).to_csv().encode("utf-8")

        col1, col2 = st.columns(2)

        with col1:
            st.download_button(
                label="Download All Food Records",
                data=records_csv,
                file_name="smart_food_rescue_records.csv",
                mime="text/csv"
            )

        with col2:
            st.download_button(
                label="Download Waste Summary",
                data=summary_csv,
                file_name="smart_food_rescue_summary.csv",
                mime="text/csv"
            )




elif page == "Smart Recommendations":

    st.subheader("🧠 Smart Business Recommendations")

    if df.empty:
        st.info("No records available for recommendations.")

    else:
        recommendation_df = df.copy()

        for column in ["Prepared", "Sold", "Unsold"]:
            recommendation_df[column] = pd.to_numeric(
                recommendation_df[column],
                errors="coerce"
            ).fillna(0)

        for product in recommendation_df["Product"].dropna().unique():

            product_records = recommendation_df[
                recommendation_df["Product"] == product
            ]

            st.markdown(f"### 🍞 {product}")

            average_sales = product_records["Sold"].mean()

            recent_sales = product_records["Sold"].tail(3)
            suggested_quantity = round(recent_sales.mean())

            waste_percentage = (
                product_records["Unsold"].sum() /
                max(product_records["Prepared"].sum(), 1)
            ) * 100

            col1, col2, col3 = st.columns(3)

            col1.metric("Average Sales", f"{average_sales:.1f}")
            col2.metric("Waste Percentage", f"{waste_percentage:.2f}%")
            col3.metric("Suggested Production", suggested_quantity)

            if waste_percentage >= 25:
                st.warning(
                    "High waste detected. Consider reviewing production."
                )
            else:
                st.success(
                    "Waste level is below the 25% alert threshold."
                )

            st.divider()



elif page == "Surplus Management":

    st.subheader("♻️ Food Surplus Management")
    st.write("Understand and manage unsold food responsibly.")

    if df.empty:
        st.info("No food records available yet.")

    else:
        surplus_df = df.copy()

        for column in ["Unsold", "Unsold Production Cost"]:
            surplus_df[column] = pd.to_numeric(
                surplus_df[column],
                errors="coerce"
            ).fillna(0)

        surplus_summary = surplus_df.groupby("Product").agg(
            Total_Unsold=("Unsold", "sum"),
            Estimated_Cost=("Unsold Production Cost", "sum")
        ).reset_index()

        st.subheader("Historical Surplus Overview")

        st.dataframe(
            surplus_summary,
            use_container_width=True,
            hide_index=True
        )

        total_unsold = surplus_summary["Total_Unsold"].sum()
        total_cost = surplus_summary["Estimated_Cost"].sum()

        col1, col2 = st.columns(2)

        col1.metric("Total Unsold Items", int(total_unsold))
        col2.metric("Unsold Production Cost", f"₹{total_cost:,.2f}")

        st.divider()

        st.subheader("💡 Surplus Management Suggestions")

        st.write("For future batches, businesses can consider:")

        st.info(
            "1. Review production quantities using historical sales data."
        )

        st.info(
            "2. Consider discounts for suitable surplus food before its "
            "safe consumption period ends."
        )

        st.info(
            "3. Consider donation through approved channels when food "
            "is safe and suitable for distribution."
        )

        st.warning(
            "Food safety comes first. Historical records do not confirm "
            "that a current batch is safe. Check storage, quality, "
            "handling and applicable food-safety requirements before "
            "any sale or donation. Unsafe food must not be distributed."
        )


st.divider()
st.caption("SMART FOOD RESCUE | Version 4.0")
