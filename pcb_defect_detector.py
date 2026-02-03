import streamlit as st
import cv2
import numpy as np
from ultralytics import YOLO
from PIL import Image
import tempfile
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from collections import Counter

# Page configuration
st.set_page_config(
    page_title="PCB Defect Detector",
    page_icon="🔍",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #FF4B4B;
        color: white;
        font-weight: bold;
        padding: 0.75rem;
        border-radius: 0.5rem;
        border: none;
        font-size: 1.1rem;
    }
    .stButton>button:hover {
        background-color: #FF6B6B;
    }
    h1 {
        color: #FF4B4B;
        text-align: center;
        padding-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border-left: 4px solid #FF4B4B;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #FF4B4B;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #666;
        text-transform: uppercase;
    }
    </style>
    """, unsafe_allow_html=True)

# Class names
CLASS_NAMES = {
    0: 'Missing Hole',
    1: 'Mouse Bite',
    2: 'Open Circuit',
    3: 'Short',
    4: 'Spur',
    5: 'Spurious Copper'
}

# Color palette for bounding boxes (BGR format)
COLORS = {
    0: (255, 0, 0),      # Blue
    1: (0, 255, 0),      # Green
    2: (0, 0, 255),      # Red
    3: (255, 255, 0),    # Cyan
    4: (255, 0, 255),    # Magenta
    5: (0, 255, 255)     # Yellow
}

# Color palette for plots (RGB format)
PLOT_COLORS = {
    'Missing Hole': '#3498db',
    'Mouse Bite': '#2ecc71',
    'Open Circuit': '#e74c3c',
    'Short': '#f39c12',
    'Spur': '#9b59b6',
    'Spurious Copper': '#1abc9c'
}

@st.cache_resource
def load_model(model_path):
    """Load the YOLO model"""
    try:
        model = YOLO(model_path)
        return model
    except Exception as e:
        st.error(f"Error loading model: {str(e)}")
        return None

def draw_detections(image, results):
    """Draw bounding boxes and labels on the image"""
    img_array = np.array(image)
    img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
    
    detections = []
    
    if len(results) > 0 and results[0].boxes is not None:
        boxes = results[0].boxes
        
        for box in boxes:
            # Get box coordinates
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            
            # Get class and confidence
            cls = int(box.cls[0])
            conf = float(box.conf[0])
            
            # Get color for this class
            color = COLORS.get(cls, (255, 255, 255))
            
            # Draw bounding box with thicker line
            cv2.rectangle(img_bgr, (x1, y1), (x2, y2), color, 3)
            
            # Prepare label
            label = f"{CLASS_NAMES[cls]}: {conf:.2%}"
            
            # Get label size
            (label_width, label_height), baseline = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2
            )
            
            # Draw label background
            cv2.rectangle(
                img_bgr,
                (x1, y1 - label_height - 10),
                (x1 + label_width + 10, y1),
                color,
                -1
            )
            
            # Draw label text
            cv2.putText(
                img_bgr,
                label,
                (x1 + 5, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2,
                cv2.LINE_AA
            )
            
            detections.append({
                'class': CLASS_NAMES[cls],
                'confidence': conf,
                'bbox': (x1, y1, x2, y2)
            })
    
    # Convert back to RGB for display
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    return img_rgb, detections

def create_defect_distribution_chart(all_detections):
    """Create a bar chart showing defect type distribution"""
    if not all_detections:
        return None
    
    defect_counts = Counter([d['class'] for d in all_detections])
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    classes = list(defect_counts.keys())
    counts = list(defect_counts.values())
    colors = [PLOT_COLORS[c] for c in classes]
    
    bars = ax.bar(classes, counts, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}',
                ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    ax.set_xlabel('Defect Type', fontsize=12, fontweight='bold')
    ax.set_ylabel('Count', fontsize=12, fontweight='bold')
    ax.set_title('Defect Type Distribution', fontsize=14, fontweight='bold', pad=20)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    
    return fig

def create_confidence_distribution_chart(all_detections):
    """Create a histogram of confidence scores"""
    if not all_detections:
        return None
    
    confidences = [d['confidence'] for d in all_detections]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.hist(confidences, bins=20, color='#3498db', alpha=0.7, edgecolor='black', linewidth=1.2)
    ax.axvline(np.mean(confidences), color='#e74c3c', linestyle='--', linewidth=2, 
               label=f'Mean: {np.mean(confidences):.2%}')
    
    ax.set_xlabel('Confidence Score', fontsize=12, fontweight='bold')
    ax.set_ylabel('Frequency', fontsize=12, fontweight='bold')
    ax.set_title('Confidence Score Distribution', fontsize=14, fontweight='bold', pad=20)
    ax.legend(fontsize=11)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    plt.tight_layout()
    
    return fig

def create_confidence_by_class_chart(all_detections):
    """Create a box plot showing confidence distribution by defect class"""
    if not all_detections:
        return None
    
    df = pd.DataFrame(all_detections)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    classes = sorted(df['class'].unique())
    data = [df[df['class'] == c]['confidence'].values for c in classes]
    colors_list = [PLOT_COLORS[c] for c in classes]
    
    bp = ax.boxplot(data, labels=classes, patch_artist=True, 
                     notch=True, showmeans=True,
                     boxprops=dict(linewidth=1.5),
                     whiskerprops=dict(linewidth=1.5),
                     capprops=dict(linewidth=1.5),
                     medianprops=dict(color='red', linewidth=2),
                     meanprops=dict(marker='D', markerfacecolor='yellow', 
                                   markeredgecolor='black', markersize=8))
    
    for patch, color in zip(bp['boxes'], colors_list):
        patch.set_facecolor(color)
        patch.set_alpha(0.6)
    
    ax.set_xlabel('Defect Type', fontsize=12, fontweight='bold')
    ax.set_ylabel('Confidence Score', fontsize=12, fontweight='bold')
    ax.set_title('Confidence Score by Defect Type', fontsize=14, fontweight='bold', pad=20)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    
    return fig

def create_defects_per_image_chart(image_results):
    """Create a bar chart showing defects per image"""
    if not image_results:
        return None
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    image_names = [result['name'] for result in image_results]
    defect_counts = [len(result['detections']) for result in image_results]
    
    bars = ax.bar(range(len(image_names)), defect_counts, color='#3498db', alpha=0.8, edgecolor='black', linewidth=1.5)
    
    # Add value labels on bars
    for i, bar in enumerate(bars):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}',
                ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    ax.set_xlabel('Image', fontsize=12, fontweight='bold')
    ax.set_ylabel('Number of Defects', fontsize=12, fontweight='bold')
    ax.set_title('Defects Per Image', fontsize=14, fontweight='bold', pad=20)
    ax.set_xticks(range(len(image_names)))
    ax.set_xticklabels([f"Img {i+1}" for i in range(len(image_names))], rotation=45, ha='right')
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    plt.tight_layout()
    
    return fig

def calculate_metrics(all_detections, num_images):
    """Calculate evaluation metrics"""
    if not all_detections:
        return None
    
    confidences = [d['confidence'] for d in all_detections]
    
    metrics = {
        'Total Images': num_images,
        'Total Detections': len(all_detections),
        'Avg Per Image': len(all_detections) / num_images if num_images > 0 else 0,
        'Average Confidence': np.mean(confidences),
        'Min Confidence': np.min(confidences),
        'Max Confidence': np.max(confidences),
        'Std Deviation': np.std(confidences),
        'Unique Defect Types': len(set([d['class'] for d in all_detections]))
    }
    
    return metrics

# Main App
st.title("🔍 PCB Defect Detection System")
st.markdown("### Upload images to detect PCB defects")

# Sidebar for model upload
with st.sidebar:
    st.header("⚙️ Configuration")
    model_file = st.file_uploader("Upload The model weights", type=['pt'])
    
    st.markdown("---")
    st.markdown("### Detectable Defects")
    for idx, name in CLASS_NAMES.items():
        st.markdown(f"• {name}")
    
    st.markdown("---")
    st.markdown("**Confidence Threshold**")
    conf_threshold = st.slider("Minimum confidence", 0.0, 1.0, 0.25, 0.05)

# Main content area
col1, col2 = st.columns(2)

with col1:
    st.subheader("📤 Upload Images")
    uploaded_files = st.file_uploader(
        "Choose PCB images",
        type=['jpg', 'jpeg', 'png'],
        accept_multiple_files=True,
        help="Upload one or more images of PCBs to detect defects"
    )

with col2:
    st.subheader("🎯 Detection Status")
    
    if uploaded_files and model_file is not None:
        st.info(f"📊 Ready to process {len(uploaded_files)} image(s)")
    elif uploaded_files:
        st.warning("⚠️ Please upload the model file in the sidebar")
    else:
        st.info("👆 Upload images to begin detection")

# Process images if uploaded and model is loaded
if uploaded_files and model_file is not None:
    # Save model temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pt') as tmp_file:
        tmp_file.write(model_file.read())
        model_path = tmp_file.name
    
    # Load model
    with st.spinner("Loading model..."):
        model = load_model(model_path)
    
    if model is not None:
        st.markdown("---")
        
        # Store all results
        image_results = []
        all_detections = []
        
        # Process each image
        for idx, uploaded_file in enumerate(uploaded_files):
            with st.expander(f"📷 Image {idx + 1}: {uploaded_file.name}", expanded=(len(uploaded_files) == 1)):
                col1, col2 = st.columns(2)
                
                with col1:
                    image = Image.open(uploaded_file)
                    st.image(image, caption="Original Image", use_container_width=True)
                
                with col2:
                    # Run inference
                    with st.spinner(f"Analyzing image {idx + 1}..."):
                        results = model(image, conf=conf_threshold)
                        
                        # Draw detections
                        annotated_image, detections = draw_detections(image, results)
                        
                        # Store results
                        image_results.append({
                            'name': uploaded_file.name,
                            'detections': detections
                        })
                        all_detections.extend(detections)
                        
                        # Display annotated image
                        st.image(annotated_image, caption="Detected Defects", use_container_width=True)
                        
                        # Display detection statistics for this image
                        if detections:
                            st.markdown(f"**Defects Found:** {len(detections)}")
                            
                            # Group by class
                            defect_counts = Counter([d['class'] for d in detections])
                            for defect, count in defect_counts.items():
                                st.markdown(f"• **{defect}:** {count}")
                        else:
                            st.success("✅ No defects detected!")
        
        # Evaluation Metrics and Graphs Section
        if all_detections:
            st.markdown("---")
            st.header("📈 Evaluation Metrics & Analytics")
            
            # Calculate metrics
            metrics = calculate_metrics(all_detections, len(uploaded_files))
            
            # Display metrics in columns
            metric_cols = st.columns(4)
            
            with metric_cols[0]:
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">Total Images</div>
                        <div class="metric-value">{metrics['Total Images']}</div>
                    </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">Total Detections</div>
                        <div class="metric-value">{metrics['Total Detections']}</div>
                    </div>
                """, unsafe_allow_html=True)
            
            with metric_cols[1]:
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">Avg Per Image</div>
                        <div class="metric-value">{metrics['Avg Per Image']:.1f}</div>
                    </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">Average Confidence</div>
                        <div class="metric-value">{metrics['Average Confidence']:.1%}</div>
                    </div>
                """, unsafe_allow_html=True)
            
            with metric_cols[2]:
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">Min Confidence</div>
                        <div class="metric-value">{metrics['Min Confidence']:.1%}</div>
                    </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">Max Confidence</div>
                        <div class="metric-value">{metrics['Max Confidence']:.1%}</div>
                    </div>
                """, unsafe_allow_html=True)
            
            with metric_cols[3]:
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">Std Deviation</div>
                        <div class="metric-value">{metrics['Std Deviation']:.3f}</div>
                    </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">Defect Types</div>
                        <div class="metric-value">{metrics['Unique Defect Types']}</div>
                    </div>
                """, unsafe_allow_html=True)
            
            st.markdown("---")
            
            # Visualization Charts
            st.subheader("📊 Visualization Charts")
            
            # Create tabs for different charts
            chart_tabs = st.tabs(["Defect Distribution", "Defects Per Image", "Confidence Histogram", "Confidence by Class"])
            
            with chart_tabs[0]:
                fig1 = create_defect_distribution_chart(all_detections)
                if fig1:
                    st.pyplot(fig1)
                    st.caption("Distribution of detected defects by type")
            
            with chart_tabs[1]:
                fig2 = create_defects_per_image_chart(image_results)
                if fig2:
                    st.pyplot(fig2)
                    st.caption("Number of defects detected in each image")
            
            with chart_tabs[2]:
                fig3 = create_confidence_distribution_chart(all_detections)
                if fig3:
                    st.pyplot(fig3)
                    st.caption("Histogram showing the distribution of confidence scores across all detections")
            
            with chart_tabs[3]:
                fig4 = create_confidence_by_class_chart(all_detections)
                if fig4:
                    st.pyplot(fig4)
                    st.caption("Box plot comparing confidence score distributions across different defect types")
            
            # Detailed detections table
            st.markdown("---")
            with st.expander("🔍 Detailed Detection Table"):
                df_detections = pd.DataFrame([
                    {
                        'Image': result['name'],
                        'Detection #': i+1,
                        'Defect Type': det['class'],
                        'Confidence': f"{det['confidence']:.2%}",
                        'Bounding Box': f"({det['bbox'][0]}, {det['bbox'][1]}) to ({det['bbox'][2]}, {det['bbox'][3]})"
                    }
                    for result in image_results
                    for i, det in enumerate(result['detections'])
                ])
                st.dataframe(df_detections, use_container_width=True)
        else:
            st.info("✅ No defects detected across all uploaded images.")

# Footer
st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: gray;'>Jiyad Hussain , Amity Institute of Artificial Intelligence</p>",
    unsafe_allow_html=True
)