import streamlit as st
import requests
import time
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))
from ai_streamlit.styles import get_custom_css

st.set_page_config(
    page_title="DocToShortVideo - AI 文档转短视频",
    page_icon="🎬",
    layout="wide",
)

st.markdown(get_custom_css(), unsafe_allow_html=True)

API_BASE_URL = "http://localhost:8000/api/v1"


def main():
    st.markdown('<h1 class="title">🎬 DocToShortVideo</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p style="text-align: center; color: #94a3b8; font-size: 1.25rem;">上传文档，AI 自动生成竖屏短视频</p>',
        unsafe_allow_html=True,
    )

    if "task_id" not in st.session_state:
        st.session_state.task_id = None
    if "status" not in st.session_state:
        st.session_state.status = None

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<div class="upload-section">', unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "📄 上传文档（PDF/DOCX/TXT",
            type=["pdf", "docx", "doc", "txt"],
        )
        if uploaded_file:
            st.success(f"已选择文件: {uploaded_file.name}")
            if st.button("🚀 开始生成"):
                with st.spinner("正在上传文档..."):
                    files = {"file": (uploaded_file.name, uploaded_file, uploaded_file.type)}
                    try:
                        response = requests.post(f"{API_BASE_URL}/upload", files=files)
                        if response.status_code == 200:
                            data = response.json()
                            st.session_state.task_id = data["task_id"]
                            st.session_state.status = "processing"
                            st.rerun()
                        else:
                            st.error(f"上传失败: {response.text}")
                    except Exception as e:
                        st.error(f"连接后端失败: {e}")
        st.markdown("</div>", unsafe_allow_html=True)

    if st.session_state.task_id and st.session_state.status:
        st.markdown("---")
        st.subheader("🔄 处理进度")
        status_placeholder = st.empty()
        progress_placeholder = st.empty()
        video_placeholder = st.empty()

        while True:
            try:
                response = requests.get(f"{API_BASE_URL}/task/{st.session_state.task_id}")
                if response.status_code == 200:
                    data = response.json()
                    status = data["status"]
                    progress = data["progress"]
                    message = data["message"]
                    current_node = data["current_node"]
                    error = data.get("error")
                    video_path = data.get("video_path")

                    with status_placeholder.container():
                        st.markdown('<div class="status-card">', unsafe_allow_html=True)
                        col_a, col_b = st.columns([1, 3])
                        with col_a:
                            if status == "success":
                                st.markdown(
                                    '<span class="success-badge">✅ 完成</span>',
                                    unsafe_allow_html=True,
                                )
                            elif status == "processing":
                                st.markdown(
                                    '<span class="processing-badge">⚡ 处理中</span>',
                                    unsafe_allow_html=True,
                                )
                            elif status == "failed":
                                st.markdown(
                                    '<span class="error-badge">❌ 失败</span>',
                                    unsafe_allow_html=True,
                                )
                            else:
                                st.markdown(
                                    '<span style="background: #64748b; color: white; padding: 0.25rem 0.75rem; border-radius: 9999px;">⏳ 等待中</span>',
                                    unsafe_allow_html=True,
                                )
                        with col_b:
                            st.write(f"**任务 ID: {st.session_state.task_id}")
                            if current_node:
                                st.write(f"当前节点: {current_node}")
                            st.write(message)
                            if error:
                                st.error(f"错误: {error}")
                        st.markdown("</div>", unsafe_allow_html=True)

                    progress_placeholder.progress(progress / 100)

                    if status == "success":
                        with video_placeholder.container():
                            st.markdown("---")
                            st.subheader("🎥 生成结果")
                            if video_path:
                                try:
                                    video_file = Path(video_path)
                                    if video_file.exists():
                                        st.video(str(video_file))
                                        with open(video_file, "rb") as f:
                                            video_data = f.read()
                                        st.markdown('<div class="download-btn">', unsafe_allow_html=True)
                                        st.download_button(
                                            label="📥 下载视频",
                                            data=video_data,
                                            file_name=video_file.name,
                                            mime="video/mp4",
                                        )
                                        st.markdown("</div>", unsafe_allow_html=True)
                                except Exception as e:
                                    st.warning("视频文件暂未完全生成，请稍后查看")
                            else:
                                st.info("视频正在生成中，请稍后...")
                        break

                    if status == "failed":
                        break

                    time.sleep(1)
                else:
                    break
            except Exception as e:
                st.error(f"获取状态失败: {e}")
                break

        st.markdown("---")
        if st.button("🔄 新任务"):
            st.session_state.task_id = None
            st.session_state.status = None
            st.rerun()


if __name__ == "__main__":
    main()
