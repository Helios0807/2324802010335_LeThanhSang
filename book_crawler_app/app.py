import streamlit as st
import pandas as pd
import plotly.express as px
from crawler import crawl_tiki_books
import os

# Page config
st.set_page_config(page_title="Phân tích dữ liệu sách Tiki", layout="wide")

st.title("📊 Ứng dụng Phân tích dữ liệu Sách từ Tiki")
st.markdown("""
Ứng dụng này giúp bạn crawl dữ liệu sách từ Tiki theo từ khóa, lưu trữ thành file CSV và phân tích bằng các biểu đồ trực quan.
""")

# Sidebar for controls
st.sidebar.header("Cấu hình Crawl")
keyword = st.sidebar.text_input("Nhập từ khóa tìm kiếm:", "sách kỹ năng")
limit = st.sidebar.slider("Số lượng sách cần lấy:", 10, 50, 30)
crawl_button = st.sidebar.button("Bắt đầu Crawl dữ liệu")

DATA_FILE = "books_data.csv"

def save_data(df):
    df.to_csv(DATA_FILE, index=False, encoding='utf-8-sig')
    return DATA_FILE

def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    return None

# State to store data
if 'df' not in st.session_state:
    st.session_state.df = load_data()

if crawl_button:
    with st.spinner(f"Đang lấy dữ liệu cho từ khóa '{keyword}'..."):
        df = crawl_tiki_books(keyword, limit)
        if df is not None and not df.empty:
            st.session_state.df = df
            save_data(df)
            st.success(f"Đã crawl thành công {len(df)} cuốn sách và lưu vào {DATA_FILE}!")
        else:
            st.error("Không tìm thấy dữ liệu hoặc có lỗi xảy ra.")

# Display Data and Charts
if st.session_state.df is not None:
    df = st.session_state.df

    tab1, tab2 = st.tabs(["📋 Dữ liệu chi tiết", "📈 Biểu đồ phân tích"])

    with tab1:
        st.subheader("Bảng dữ liệu sách")
        st.dataframe(df, use_container_width=True)

        # Download button
        csv = df.to_csv(index=False, encoding='utf-8-sig').encode('utf-8-sig')
        st.download_button(
            label="Tải về file CSV",
            data=csv,
            file_name='tiki_books.csv',
            mime='text/csv',
        )

    with tab2:
        st.subheader("Phân tích dữ liệu bằng biểu đồ")

        col1, col2 = st.columns(2)

        with col1:
            # 1. Biểu đồ cột: So sánh số lượng bán
            st.markdown("### Top 10 sách bán chạy nhất")
            top_sold = df.sort_values(by='Số lượng bán', ascending=False).head(10)
            fig1 = px.bar(top_sold, x='Số lượng bán', y='Tên sách', orientation='h',
                          title="Số lượng đã bán (Top 10)",
                          color='Số lượng bán',
                          labels={'Tên sách': 'Tên sách', 'Số lượng bán': 'Số lượng đã bán'})
            fig1.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(fig1, use_container_width=True)

        with col2:
            # 2. Biểu đồ tròn: Tỷ lệ theo Tác giả
            st.markdown("### Tỷ lệ sách theo Tác giả (Top 5)")
            author_counts = df['Tác giả'].value_counts().reset_index()
            author_counts.columns = ['Tác giả', 'Số lượng']
            fig2 = px.pie(author_counts.head(5), values='Số lượng', names='Tác giả',
                          title="Tỷ lệ Tác giả trong kết quả")
            st.plotly_chart(fig2, use_container_width=True)

        # 3. Biểu đồ phân tán: Giá tiền vs Đánh giá
        st.markdown("### Tương quan giữa Giá tiền và Mức đánh giá")
        fig3 = px.scatter(df, x='Giá tiền', y='Đánh giá',
                         size='Số lượng bán', color='Đánh giá',
                         hover_name='Tên sách',
                         title="Giá tiền vs Đánh giá (Kích thước điểm là số lượng bán)",
                         labels={'Giá tiền': 'Giá tiền (VNĐ)', 'Đánh giá': 'Mức đánh giá (sao)'})
        st.plotly_chart(fig3, use_container_width=True)

        # 4. Biểu đồ cột: Theo Nhà xuất bản
        st.markdown("### Thống kê theo Nhà xuất bản")
        pub_counts = df['Nhà xuất bản'].value_counts().reset_index()
        pub_counts.columns = ['Nhà xuất bản', 'Số lượng']
        fig4 = px.bar(pub_counts.head(10), x='Nhà xuất bản', y='Số lượng',
                      title="Số lượng sách theo Nhà xuất bản (Top 10)",
                      color='Số lượng')
        st.plotly_chart(fig4, use_container_width=True)

else:
    st.info("Vui lòng nhập từ khóa và nhấn 'Bắt đầu Crawl dữ liệu' để xem kết quả.")
