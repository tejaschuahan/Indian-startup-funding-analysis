import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


st.set_page_config(layout="wide", page_title="Indian Startup Funding Analysis")


sns.set_theme(style="whitegrid", palette="muted", font_scale=1.1)


@st.cache_data
def load_data():
  
    df = pd.read_csv("startup_funding_cleaned.csv")

  
    if 'Date dd/mm/yyyy' in df.columns:
        df.rename(columns={'Date dd/mm/yyyy': 'date'}, inplace=True)
    
 
    df['date'] = pd.to_datetime(df['date'], errors='coerce')


    df.dropna(subset=['date'], inplace=True)

    
    df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]
    df.rename(columns={'city__location': 'city_location'}, inplace=True) 

    
    df['amount_in_usd'] = pd.to_numeric(df['amount_in_usd'].astype(str).str.replace(',', ''), errors='coerce')
    
    
    df.dropna(subset=['amount_in_usd'], inplace=True)

    
    df['industry_vertical'] = df['industry_vertical'].str.strip().str.lower()
    sector_corrections = {
        'ecommerse': 'e-commerce',
        'e-commerse': 'e-commerce',
        'ecommerce': 'e-commerce',
        'ecommerce marketplace': 'e-commerce',
        'consumer internet': 'e-commerce',  
        'b2b platform': 'b2b'               
    }
    df['industry_vertical'] = df['industry_vertical'].replace(sector_corrections).str.title()

    return df


df = load_data()



st.sidebar.title("Analysis Dashboard")


analysis_option = st.sidebar.selectbox(
    "Choose an Analysis to Display:",
    [
        "Home",
        "Overall Funding Trends",
        "Top 10 Most Active Investors",
        "Top 10 Investors by Amount",
        "Top 10 Most Funded Sectors",
        "Top 10 Startup Cities"
    ]
)
st.sidebar.markdown("---")
st.sidebar.info(
    
    "Select different options from the dropdown above to explore different insights."
)



if analysis_option == "Home":
    st.title("Indian Startup Funding Analysis")
    st.markdown("""
    Welcome to the Indian Startup Funding Analysis dashboard!

    This interactive app explores the Indian startup scene using a detailed funding dataset. After cleaning and organizing the data, it brings out the main patterns and takeaways in a simple, easy-to-understand way.\n
    **What you can explore:**
    - **Overall Trends:** How has the total funding amount changed over the years?
    - **Key Players:** Who are the most active investors and who has invested the most capital?
    - **Hot Sectors:** Which industries are attracting the most investment?
    - **Startup Hubs:** Which cities are the epicenters of startup activity?

    
    """)
    st.header("Raw Data Preview")
    st.dataframe(df.head())


elif analysis_option == "Overall Funding Trends":
    st.title("Overall Funding Trends Over Time")
    st.write("This chart shows the total amount of funding received by Indian startups each year. It helps to understand the growth and cycles of the startup ecosystem over time.")

    
    funding_trend = df.groupby(df['date'].dt.year)['amount_in_usd'].sum().sort_index()

   
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.lineplot(x=funding_trend.index, y=funding_trend.values, marker="o", ax=ax, color="#f41b1b")

    ax.set_title("Indian Startup Funding Trends Over Time", fontsize=16)
    ax.set_xlabel("Year")
    ax.set_ylabel("Total Funding (Billions)")
    ax.tick_params(axis='x', rotation=45)


    ax.yaxis.set_major_formatter(lambda x, pos: f'${x/1e9:.1f}B')
    
    st.pyplot(fig)


elif analysis_option == "Top 10 Most Active Investors":
    st.title("Top 10 Most Active Investors (By Number of Investments)")
    st.write("This analysis identifies the investors who have made the highest number of investments.")

  
    junk_investors = ['undisclosed investors', 'undisclosed investor', 'unnamed investor', 'individual investor', 'investor', 'N/A', '', 'nan']
    
    
    top_investors = (df['investors_name'].astype(str)
                     .dropna()
                     .str.split(',')
                     .explode()
                     .str.strip()
                     .str.lower()
                     .loc[lambda x: ~x.isin(junk_investors)]
                     .value_counts()
                     .head(10))

    top_investors.index = top_investors.index.str.title()

    
    fig, ax = plt.subplots(figsize=(12, 8))
    sns.barplot(x=top_investors.values, y=top_investors.index, palette="viridis", ax=ax)
    
    ax.set_title("Top 10 Most Active Investors in Indian Startups", fontsize=16)
    ax.set_xlabel("Number of Investments Made")
    ax.set_ylabel("Investor Name")

    st.pyplot(fig)
    st.write("### Data Table:")
    st.dataframe(top_investors)


elif analysis_option == "Top 10 Investors by Amount":
    st.title("Top 10 Investors by Total Amount Invested")
    st.write("This chart ranks investors by the total sum of money they have invested.")

   
    investments_expanded = (df[['investors_name', 'amount_in_usd']].copy()
                            .assign(investors_name=df['investors_name'].astype(str).str.split(','))
                            .explode('investors_name'))

    investments_expanded['investors_name'] = investments_expanded['investors_name'].str.strip().str.lower()
    
    junk_investors = ['undisclosed investors', 'undisclosed investor', 'unnamed investor', 'individual investor', 'investor', '']
    investments_expanded = investments_expanded[~investments_expanded['investors_name'].isin(junk_investors)]

    
    top_investors_by_sum = (investments_expanded.groupby('investors_name')['amount_in_usd']
                            .sum()
                            .sort_values(ascending=False)
                            .head(10))

    top_investors_by_sum.index = top_investors_by_sum.index.str.title()
    
    
    fig, ax = plt.subplots(figsize=(12, 8))
    sns.barplot(x=top_investors_by_sum.values, y=top_investors_by_sum.index, palette="crest", ax=ax)
    
    ax.set_title("Top 10 Investors by Total Amount Invested", fontsize=16)
    ax.set_xlabel("Total Amount Invested (Billions)")
    ax.set_ylabel("Investor Name")
    ax.xaxis.set_major_formatter(lambda x, pos: f'${x/1e9:.2f}B')

    st.pyplot(fig)
    st.write("### Data Table:")
    st.dataframe(top_investors_by_sum)


elif analysis_option == "Top 10 Most Funded Sectors":
    st.title("Top 10 Most Funded Sectors")
    st.write("This visualization highlights the industries  that have attracted the most funding, indicating which sectors are booming.")

    
    top_sectors = (df.groupby('industry_vertical')['amount_in_usd']
                   .sum()
                   .sort_values(ascending=False)
                   .head(10))

    
    fig, ax = plt.subplots(figsize=(12, 8))
    sns.barplot(y=top_sectors.index, x=top_sectors.values, palette="plasma", ax=ax)
    
    ax.set_title("Top 10 Most Funded Sectors in Indian Startups", fontsize=16)
    ax.set_xlabel("Total Funding (Billions)")
    ax.set_ylabel("Industry / Sector")
    ax.xaxis.set_major_formatter(lambda x, pos: f'${x/1e9:.1f}B')

    st.pyplot(fig)
    st.write("### Data Table:")
    st.dataframe(top_sectors)


elif analysis_option == "Top 10 Startup Cities":
    st.title("Top 10 Startup Hubs in India (By Deal Count)")
    st.write("This chart shows which cities have the highest number of funded startups, identifying the key startup ecosystems across the country.")

    
    df['city_location'] = df['city_location'].astype(str).str.strip().str.lower()
    missing_values_to_exclude = ['nan', 'null', 'none', 'n/a', '']
    df_cities = df[~df['city_location'].isin(missing_values_to_exclude)]
    
    city_corrections = {'delhi': 'new delhi', 'bangalore': 'bengaluru', 'gurgaon': 'gurugram'}
    df_cities['city_location'] = df_cities['city_location'].replace(city_corrections).str.title()

   
    top_cities = df_cities['city_location'].value_counts().head(10)

    
    fig, ax = plt.subplots(figsize=(12, 8))
    sns.barplot(y=top_cities.index, x=top_cities.values, palette="mako", ax=ax)
    
    ax.set_title("Top 10 Most Active Startup Hubs in India", fontsize=16)
    ax.set_xlabel("Number of Funded Startups")
    ax.set_ylabel("City")

    st.pyplot(fig)
    st.write("### Data Table:")
    st.dataframe(top_cities)


