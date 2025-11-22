import streamlit as st
import pandas as pd
import sqlite3
import pickle
import plotly.express as px
import plotly.graph_objects as go
import os
from styles import get_custom_css, card_component

# Configuration
st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject Custom CSS
st.markdown(get_custom_css(), unsafe_allow_html=True)

# Database Connection
DB_PATH = 'student_performance.db'

@st.cache_data
def load_data():
    conn = sqlite3.connect(DB_PATH)
    query = """
    SELECT 
        sc.score_id,
        st.first_name || ' ' || st.last_name as student_name,
        st.gender,
        st.class,
        s.subject_name,
        t.first_name || ' ' || t.last_name as teacher_name,
        sc.exam_1,
        sc.exam_2,
        sc.exam_3,
        sc.total_attendance,
        sc.total_mark
    FROM scores sc
    JOIN students st ON sc.student_id = st.student_id
    JOIN subjects s ON sc.subject_id = s.subject_id
    JOIN teachers t ON sc.teacher_id = t.teacher_id
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

@st.cache_resource
def load_models():
    models = {}
    try:
        with open('models/score_predictor.pkl', 'rb') as f:
            models['reg'] = pickle.load(f)
        with open('models/performance_classifier.pkl', 'rb') as f:
            models['clf'] = pickle.load(f)
    except FileNotFoundError:
        st.error("Models not found. Please run training script first.")
    return models

df = load_data()
models = load_models()

# Sidebar
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Overview", "Advanced Insights", "ML Insights", "Raw Data"])

st.sidebar.markdown("---")
st.sidebar.markdown("### Filters")
selected_subject = st.sidebar.multiselect("Select Subject", df['subject_name'].unique(), default=df['subject_name'].unique())
selected_class = st.sidebar.multiselect("Select Class", df['class'].unique(), default=df['class'].unique())

# Filter Data
filtered_df = df[df['subject_name'].isin(selected_subject) & df['class'].isin(selected_class)]

if page == "Overview":
    st.title("🎓 Student Performance Dashboard")
    st.markdown("### Key Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    avg_score = filtered_df['total_mark'].mean()
    avg_attendance = filtered_df['total_attendance'].mean()
    total_students = filtered_df['student_name'].nunique()
    top_performer = filtered_df.loc[filtered_df['total_mark'].idxmax()]['student_name'] if not filtered_df.empty else "N/A"
    
    with col1:
        st.markdown(card_component("Average Score", f"{avg_score:.1f}", "Across all selected subjects"), unsafe_allow_html=True)
    with col2:
        st.markdown(card_component("Avg Attendance", f"{avg_attendance:.1f}/10", "Lectures attended"), unsafe_allow_html=True)
    with col3:
        st.markdown(card_component("Total Students", f"{total_students}", "Active students"), unsafe_allow_html=True)
    with col4:
        st.markdown(card_component("Top Performer", top_performer.split()[0], "Highest total mark"), unsafe_allow_html=True)

    st.markdown("### Recent Performance Trends")
    
    # Chart: Average Score by Subject
    fig_bar = px.bar(
        filtered_df.groupby('subject_name')['total_mark'].mean().reset_index(),
        x='subject_name',
        y='total_mark',
        color='total_mark',
        color_continuous_scale=['#00f5ff', '#b537f2'],
        title="Average Score by Subject"
    )
    fig_bar.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#e0e7ff'
    )
    st.plotly_chart(fig_bar, use_container_width=True)

elif page == "Advanced Insights":
    st.title("📈 Deep Analytics & Trends")
    
    conn = sqlite3.connect(DB_PATH)
    
    # 1. Subject Performance Gap (Heatmap Logic)
    st.markdown("### 🌡️ Subject Performance vs Global Average")
    st.info("This heatmap shows how each subject performed relative to the school's average for that month. Red means above average, Blue means below.")
    
    query_gap = """
    SELECT 
        strftime('%Y-%m', sc.exam_date) as month,
        s.subject_name,
        AVG(sc.total_mark) - (SELECT AVG(total_mark) FROM scores s2 
                              WHERE strftime('%Y-%m', s2.exam_date) = strftime('%Y-%m', sc.exam_date)) as performance_gap
    FROM scores sc
    JOIN subjects s ON sc.subject_id = s.subject_id
    GROUP BY month, s.subject_name
    ORDER BY month;
    """
    df_gap = pd.read_sql_query(query_gap, conn)
    
    if not df_gap.empty:
        pivot_gap = df_gap.pivot(index='subject_name', columns='month', values='performance_gap')
        fig_heat = px.imshow(pivot_gap, 
                             labels=dict(x="Month", y="Subject", color="Gap"),
                             x=pivot_gap.columns,
                             y=pivot_gap.index,
                             color_continuous_scale='RdBu_r',
                             origin='lower')
        fig_heat.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font_color='#e0e7ff')
        st.plotly_chart(fig_heat, use_container_width=True)

    col1, col2 = st.columns(2)
    
    with col1:
        # 2. Attendance Volatility
        st.markdown("### 📉 Attendance Volatility")
        st.caption("Variance (Max - Min) in attendance per month.")
        query_vol = """
        SELECT 
            strftime('%Y-%m', exam_date) as month,
            (MAX(total_attendance) - MIN(total_attendance)) as attendance_variance
        FROM scores
        GROUP BY month
        ORDER BY month;
        """
        df_vol = pd.read_sql_query(query_vol, conn)
        fig_vol = px.bar(df_vol, x='month', y='attendance_variance', title="Monthly Attendance Variance")
        fig_vol.update_traces(marker_color='#ff006e')
        fig_vol.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font_color='#e0e7ff')
        st.plotly_chart(fig_vol, use_container_width=True)
        
    with col2:
        # 3. Teacher Impact (Expanded)
        st.markdown("### 👨‍🏫 Teacher Impact Analysis")
        
        tab1, tab2, tab3 = st.tabs(["At-Risk Support", "Value Added", "Consistency"])
        
        with tab1:
            st.caption("Avg score of students with < 5 attendance.")
            query_risk = """
            SELECT 
                t.first_name || ' ' || t.last_name as teacher_name,
                AVG(sc.total_mark) as avg_score_for_at_risk
            FROM scores sc
            JOIN teachers t ON sc.teacher_id = t.teacher_id
            WHERE sc.student_id IN (
                SELECT student_id FROM scores WHERE total_attendance < 5
            )
            GROUP BY t.teacher_id
            HAVING COUNT(sc.score_id) > 5
            ORDER BY avg_score_for_at_risk DESC
            LIMIT 5;
            """
            df_risk = pd.read_sql_query(query_risk, conn)
            fig_risk = px.bar(df_risk, x='avg_score_for_at_risk', y='teacher_name', orientation='h', title="Best Teachers for At-Risk Students")
            fig_risk.update_traces(marker_color='#00ff9f')
            fig_risk.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font_color='#e0e7ff')
            st.plotly_chart(fig_risk, use_container_width=True)
            
        with tab2:
            st.caption("Performance relative to subject average.")
            query_value = """
            SELECT 
                t.first_name || ' ' || t.last_name as teacher_name,
                s.subject_name,
                AVG(sc.total_mark) - (SELECT AVG(total_mark) FROM scores s2 WHERE s2.subject_id = sc.subject_id) as value_added
            FROM scores sc
            JOIN teachers t ON sc.teacher_id = t.teacher_id
            JOIN subjects s ON sc.subject_id = s.subject_id
            GROUP BY t.teacher_id, s.subject_name
            ORDER BY value_added DESC
            LIMIT 10;
            """
            df_value = pd.read_sql_query(query_value, conn)
            fig_val = px.scatter(df_value, x='value_added', y='teacher_name', color='subject_name', size_max=15, title="Top Teachers by Value Added")
            fig_val.add_vline(x=0, line_dash="dash", line_color="white")
            fig_val.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font_color='#e0e7ff')
            st.plotly_chart(fig_val, use_container_width=True)
            
        with tab3:
            st.caption("Consistency (Lower deviation = More consistent).")
            query_cons = """
            SELECT 
                t.first_name || ' ' || t.last_name as teacher_name,
                AVG(ABS(sc.total_mark - (SELECT AVG(total_mark) FROM scores s2 WHERE s2.teacher_id = t.teacher_id))) as avg_deviation
            FROM scores sc
            JOIN teachers t ON sc.teacher_id = t.teacher_id
            GROUP BY t.teacher_id
            HAVING COUNT(sc.score_id) > 10
            ORDER BY avg_deviation ASC
            LIMIT 5;
            """
            df_cons = pd.read_sql_query(query_cons, conn)
            st.table(df_cons)
    
    conn.close()

elif page == "ML Insights":
    st.title("🤖 Machine Learning Insights")
    
    st.markdown("""
    <div class="neon-card">
        <h3>Predict Student Performance</h3>
        <p>Enter student details to predict their final score and performance category.</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Input Features")
        attendance = st.slider("Attendance (0-10)", 0, 10, 8)
        exam1 = st.number_input("Exam 1 Score", 0.0, 100.0, 75.0)
        exam2 = st.number_input("Exam 2 Score", 0.0, 100.0, 75.0)
        gender = st.selectbox("Gender", ["Male", "Female"])
        
    with col2:
        st.subheader("Prediction Results")
        if st.button("Predict Performance"):
            if 'reg' in models and 'clf' in models:
                # Prepare input
                # Regression input: ['total_attendance', 'exam_1', 'exam_2']
                input_reg = pd.DataFrame([[attendance, exam1, exam2]], columns=['total_attendance', 'exam_1', 'exam_2'])
                pred_score = models['reg'].predict(input_reg)[0]
                
                # Classification input: ['total_attendance', 'gender_code', 'exam_1']
                gender_code = 0 if gender == 'Male' else 1
                input_clf = pd.DataFrame([[attendance, gender_code, exam1]], columns=['total_attendance', 'gender_code', 'exam_1'])
                pred_group = models['clf'].predict(input_clf)[0]
                
                st.markdown(card_component("Predicted Total Score", f"{pred_score:.2f}"), unsafe_allow_html=True)
                st.markdown(card_component("Predicted Category", f"{pred_group}"), unsafe_allow_html=True)
            else:
                st.error("Models not loaded.")

elif page == "Raw Data":
    st.title("📄 Raw Data")
    st.dataframe(filtered_df, use_container_width=True)
