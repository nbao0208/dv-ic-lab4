import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# 1. CẤU HÌNH TRANG STREAMLIT
st.set_page_config(page_title="Dashboard Đánh Giá Diễn Giả", layout="wide")

# 2. HÀM TẠO DỮ LIỆU (Cache để không bị chạy lại mỗi lần tương tác)
@st.cache_data
def load_data():
    np.random.seed(42) # Cố định seed để biểu đồ không nhảy lung tung
    num_speakers = 150
    speaker_ids = [str(i) for i in range(100, 100 + num_speakers) if i != 323]
    
    def generate_scores(n):
        scores = np.random.normal(loc=4.2, scale=0.4, size=n)
        return np.clip(np.round(scores, 1), 3.2, 5.0)

    data = {
        'Mã Diễn Giả': speaker_ids,
        'Tổng quan': generate_scores(len(speaker_ids)),
        'Nội dung': generate_scores(len(speaker_ids)),
        'Kỹ năng trình bày': generate_scores(len(speaker_ids)),
        'Tính thực tiễn': generate_scores(len(speaker_ids))
    }
    df = pd.DataFrame(data)
    
    # Dữ liệu Diễn giả 323 (như trong ảnh)
    speaker_323_data = pd.DataFrame([{
        'Mã Diễn Giả': '323',
        'Tổng quan': 4.5,
        'Nội dung': 4.8,
        'Kỹ năng trình bày': 4.6,
        'Tính thực tiễn': 4.2
    }])
    
    df = pd.concat([speaker_323_data, df], ignore_index=True)
    return df

df = load_data()
categories = ['Tổng quan', 'Nội dung', 'Kỹ năng trình bày', 'Tính thực tiễn']

# 3. GIAO DIỆN STREAMLIT
st.title("So sánh Điểm Đánh giá Diễn giả")

# Cho phép chọn diễn giả để xem (Mặc định là 323)
selected_speaker = st.selectbox("Chọn Mã Diễn Giả để làm nổi bật:", df['Mã Diễn Giả'].unique(), index=0)

st.markdown(f"**Diễn giả {selected_speaker}** so với tất cả các diễn giả khác")

# 4. XÂY DỰNG BIỂU ĐỒ BẰNG PLOTLY
# Tạo 4 subplots nằm ngang
fig = make_subplots(rows=1, cols=4, subplot_titles=categories, shared_yaxes=True, horizontal_spacing=0.02)

for i, category in enumerate(categories):
    col = i + 1
    
    # Tính toán trung bình và độ lệch chuẩn để vẽ dải màu nền
    mean_val = df[category].mean()
    std_val = df[category].std()
    
    # Thêm dải màu xanh nhạt (Khoảng trung bình +/- 1 Std Dev)
    fig.add_hrect(
        y0=mean_val - std_val, y1=mean_val + std_val,
        fillcolor="#F0F4F8", opacity=0.5, line_width=0,
        row=1, col=col
    )
    
    # Thêm đường gạch ngang nét đứt cho giá trị trung bình
    fig.add_hline(
        y=mean_val, line_dash="dash", line_color="#A0A0A0", line_width=1.5,
        row=1, col=col
    )

    # Tách dữ liệu: Diễn giả được chọn vs Các diễn giả khác
    other_speakers = df[df['Mã Diễn Giả'] != selected_speaker]
    target_speaker = df[df['Mã Diễn Giả'] == selected_speaker]
    
    # Tạo giá trị Jitter (xáo trộn trục X) để các điểm không đè lên nhau
    jitter_others = np.random.uniform(-0.15, 0.15, size=len(other_speakers))
    jitter_target = [0] # Điểm nổi bật nằm ở chính giữa
    
    # Vẽ các chấm của các diễn giả khác
    fig.add_trace(go.Scatter(
        x=jitter_others,
        y=other_speakers[category],
        mode='markers',
        marker=dict(
            color='#D5C7B7', # Màu nâu nhạt
            size=10,
            line=dict(color='#5A5A5A', width=1.5), # Viền xám đậm
            opacity=0.7
        ),
        hovertext=other_speakers['Mã Diễn Giả'],
        hovertemplate="Diễn giả: %{hovertext}<br>Điểm: %{y}<extra></extra>",
        showlegend=False
    ), row=1, col=col)
    
    # Vẽ chấm nổi bật của diễn giả được chọn
    target_score = target_speaker[category].values[0]
    fig.add_trace(go.Scatter(
        x=jitter_target,
        y=[target_score],
        mode='markers+text',
        text=[f"{target_score}"], # Hiển thị điểm số bên trong chấm
        textposition="middle center",
        textfont=dict(color="black", size=12, family="Arial Black"),
        marker=dict(
            color='#5B84B1', # Màu xanh dương nhạt (như trong ảnh)
            size=35, # Kích thước lớn
            line=dict(color='#3A5A78', width=2), # Viền đậm
            opacity=0.9
        ),
        hoverinfo='skip',
        showlegend=False
    ), row=1, col=col)

# 5. TÙY CHỈNH GIAO DIỆN BIỂU ĐỒ (LAYOUT)
fig.update_layout(
    height=600,
    plot_bgcolor='white',
    paper_bgcolor='#F8F9FA',
    margin=dict(l=40, r=40, t=60, b=40),
    font=dict(size=14, color="#333333")
)

# Xóa lưới và trục X (vì trục X chỉ dùng để tạo Jitter)
fig.update_xaxes(showticklabels=False, showgrid=False, zeroline=False)

# Tùy chỉnh trục Y (Chỉ hiển thị lưới ở các mốc điểm)
fig.update_yaxes(
    range=[3.0, 5.2], # Cố định khoảng từ 3.0 đến 5.2
    tickmode='linear',
    tick0=3.5, dtick=0.5,
    showgrid=True, gridcolor='#EFEFEF',
    zeroline=False,
    col=1 # Chỉ hiện nhãn trục Y ở cột đầu tiên
)

# Hiển thị biểu đồ lên Streamlit
st.plotly_chart(fig, use_container_width=True)