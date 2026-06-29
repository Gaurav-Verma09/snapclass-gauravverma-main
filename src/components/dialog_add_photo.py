import streamlit as st
from PIL import Image
from src.database.db import enroll_student_to_subject
from src.database.config import supabase
import time



@st.dialog("Capture or upload photos")
def add_photos_dialog():

    st.write('Add classroom photos to scan for attendance')

    if 'attendance_images' not in st.session_state:
        st.session_state.attendance_images=[]
    if 'attendance_image_names' not in st.session_state:
        st.session_state.attendance_image_names=set()
    if 'photo_tab' not in st.session_state:
        st.session_state.photo_tab='camera'

    t1,t2=st.columns(2)
    with t1:
        type_camera="primary" if st.session_state.photo_tab=='camera' else 'tertiary'
        if st.button('Camera', type=type_camera, width='stretch'):
            st.session_state.photo_tab='camera'

    with t2:
        type_upload="primary" if st.session_state.photo_tab=='upload' else 'tertiary'
        if st.button('Upload photos', type=type_upload, width='stretch'):
            st.session_state.photo_tab='upload'

    if st.session_state.photo_tab=='camera':
        cam_photo=st.camera_input('Take Snapshot', key='dialog_cam')
        if cam_photo:
            image=Image.open(cam_photo).convert("RGB").copy()
            st.session_state.attendance_images.append(image)
            st.toast('Photo Captured')
            st.rerun()

    if st.session_state.photo_tab=="upload":
        uploaded_files=st.file_uploader('choose image files', type=['jpg','png', 'jpeg'], accept_multiple_files=True,key='dialog_upload')

        if uploaded_files:
            added_count=0
            for f in uploaded_files:
                image_key=f"{f.name}_{f.size}"
                if image_key in st.session_state.attendance_image_names:
                    continue
                image=Image.open(f).convert("RGB").copy()
                st.session_state.attendance_images.append(image)
                st.session_state.attendance_image_names.add(image_key)
                added_count+=1
            if added_count:
                st.toast(f'{added_count} photo(s) uploaded successfully')
                st.rerun()
            else:
                st.info('Selected photo(s) are already added')

    st.divider()
    if st.button('Done', type='primary', width='stretch'):
        st.rerun()


    
