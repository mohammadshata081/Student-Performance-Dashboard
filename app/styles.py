def get_custom_css():
    return """
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">
    <style>
        /* General Settings */
        .stApp {
            background: linear-gradient(135deg, #0a0e1a 0%, #1a0d2e 50%, #0a0e1a 100%);
            background-size: 200% 200%;
            animation: gradientShift 15s ease infinite;
            font-family: 'Inter', sans-serif;
            color: #e0e7ff;
        }
        
        @keyframes gradientShift {
            0%, 100% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
        }

        h1, h2, h3, h4, h5, h6 {
            font-family: 'Inter', sans-serif;
            font-weight: 700;
            color: #ffffff;
        }

        /* Neon Card Style */
        .neon-card {
            background: rgba(15, 20, 25, 0.85);
            backdrop-filter: blur(20px);
            border: 1px solid rgba(0, 245, 255, 0.15);
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
            transition: all 0.3s ease;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        
        .neon-card:hover {
            transform: translateY(-5px);
            border-color: rgba(0, 245, 255, 0.6);
            box-shadow: 0 0 20px rgba(0, 245, 255, 0.2);
        }

        /* Metric Value Style */
        .metric-value {
            font-size: 2.5rem;
            font-weight: 800;
            background: linear-gradient(135deg, #00f5ff, #b537f2, #ff006e);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            filter: drop-shadow(0 0 10px rgba(0, 245, 255, 0.4));
        }

        .metric-label {
            font-size: 0.9rem;
            color: #94a3b8;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        /* Custom Button */
        .stButton > button {
            background: linear-gradient(135deg, #00f5ff, #b537f2);
            border: none;
            color: white;
            padding: 10px 24px;
            border-radius: 8px;
            font-weight: 600;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(0, 245, 255, 0.3);
        }

        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 0 30px rgba(0, 245, 255, 0.6);
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background-color: rgba(10, 14, 26, 0.95);
            border-right: 1px solid rgba(0, 245, 255, 0.1);
        }
        
        /* Dataframe styling */
        [data-testid="stDataFrame"] {
            background: rgba(15, 20, 25, 0.6);
            border-radius: 10px;
            padding: 10px;
        }
    </style>
    """

def card_component(title, value, description=""):
    return f"""
    <div class="neon-card">
        <div class="metric-label">{title}</div>
        <div class="metric-value">{value}</div>
        <div style="color: #64748b; font-size: 0.8rem; margin-top: 5px;">{description}</div>
    </div>
    """
