import streamlit as st
import json
import subprocess
import os

# --- 1. 페이지 기본 설정 ---
st.set_page_config(page_title="KW-SCHEDULER", page_icon="📅", layout="wide")

# --- 2. 상태 관리 (Session State) 초기화 ---
if 'page' not in st.session_state:
    st.session_state.page = 'login'
if 'request_data' not in st.session_state:
    st.session_state.request_data = {}
if 'is_run' not in st.session_state:
    st.session_state.is_run = False
if 'skeleton_options' not in st.session_state:
    st.session_state.skeleton_options = []
if 'filler_options' not in st.session_state:
    st.session_state.filler_options = []
if 'student_id' not in st.session_state:
    st.session_state.student_id = ""
if 'user_db' not in st.session_state:
    st.session_state.user_db = {}
if '_login_key' not in st.session_state:
    st.session_state._login_key = ""
if 'skeleton_filler_map' not in st.session_state:
    # 스켈레턴ID별 필러 옵션 캐시 {"SKEL-1": [...], "SKEL-2": [...]}
    st.session_state.skeleton_filler_map = {}
if 'active_skeleton_id' not in st.session_state:
    st.session_state.active_skeleton_id = ""

# --- 3. 공통 CSS 테마 적용 (design 폴더 색감/구조 참고) ---
def apply_custom_theme():
    st.markdown("""
    <style>
    .stApp { background-color: #F0EFEA; }
    .top-bar {
        background-color: #6C5449; padding: 15px 20px; color: white;
        border-radius: 10px 10px 0 0; display: flex; justify-content: space-between; margin-bottom: 30px;
    }
    div[data-testid="column"]:has(.form-header) {
        background-color: #D3C9C1; padding: 30px; border-radius: 10px;
        box-shadow: 0px 4px 6px rgba(0, 0, 0, 0.1);
    }
    .form-header {
        background-color: #6C5449; color: white; padding: 10px;
        border-radius: 5px 5px 0 0; margin: -30px -30px 20px -30px; font-weight: bold; font-size: 18px;
    }
    div.stButton > button:first-child {
        background-color: #6C5449; color: white; border-radius: 8px; border: none; font-weight: bold; margin-top: 15px;
    }
    div.stButton > button:first-child:hover { background-color: #564239; color: white; }
    button[data-baseweb="tab"] { font-weight: bold; font-size: 16px; }
    </style>
    """, unsafe_allow_html=True)

# --- 4-1. Phase 1: 로그인 화면 ---
def show_login_page():
    st.markdown("<div class='top-bar'><span style='font-weight: bold;'>KW-SCHEDULER</span><span>👤 로그인 해주세요</span></div>", unsafe_allow_html=True)
    _, col, _ = st.columns([1, 8, 1])
    with col:
        st.markdown("<div class='form-header'>Log in</div>", unsafe_allow_html=True)
        st.markdown("<h1 style='text-align: center; color: white; font-size: 50px; margin-bottom: 20px;'>👤</h1>", unsafe_allow_html=True)
        
        input_id = st.text_input("아이디 (학번)", label_visibility="collapsed", placeholder="아이디(학번)를 입력하세요", key="login_id_input")
        input_pw = st.text_input("비밀번호", type="password", label_visibility="collapsed", placeholder="비밀번호를 입력하세요", key="login_pw_input")
        st.text_input("이름", label_visibility="collapsed", placeholder="이름을 입력하세요 (선택)")
        
        if st.button("로그인 진행", use_container_width=True):
            if input_id and input_pw:
                db_key = f"{input_id}:{input_pw}"
                st.session_state.student_id = input_id
                st.session_state._login_key = db_key
                # 기존 저장된 데이터 복원
                if db_key in st.session_state.user_db:
                    saved = st.session_state.user_db[db_key]
                    st.session_state.request_data = saved.get('request_data', {})
                    st.session_state.skeleton_options = saved.get('skeleton_options', [])
                    st.session_state.filler_options = saved.get('filler_options', [])
                    st.session_state.is_run = saved.get('is_run', False)
                    if st.session_state.request_data:
                        st.session_state.page = 'main_schedule'
                    else:
                        st.session_state.page = 'academic_info'
                else:
                    st.session_state.request_data = {}
                    st.session_state.skeleton_options = []
                    st.session_state.filler_options = []
                    st.session_state.is_run = False
                    st.session_state.page = 'academic_info'
                st.rerun()
            else:
                st.warning("학번과 비밀번호를 모두 입력해주세요.")

# --- 4-2. Phase 2: 학적 정보 입력 화면 ---
def show_academic_info_page():
    topbar_col, home_col = st.columns([10, 1])
    with topbar_col:
        st.markdown(f"<div class='top-bar'><span style='font-weight: bold;'>KW-SCHEDULER</span><span>👤 {st.session_state.student_id}</span></div>", unsafe_allow_html=True)
    with home_col:
        st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)
        if st.button("🏠 홈", key="academic_home_btn", use_container_width=True):
            st.session_state.page = 'login'
            st.session_state.student_id = ""
            st.rerun()
    # 상단 바를 포함한 전체 영역과 동일한 종대 상자를 만듦
    st.markdown("""
        <style>
        .academic-box {
            background-color: #D3C9C1;
            border-radius: 10px;
            padding: 30px 35px;
            box-shadow: 0px 4px 6px rgba(0,0,0,0.1);
            margin-top: 10px;
        }
        .academic-box .form-header {
            background-color: #6C5449;
            color: white;
            padding: 10px 15px;
            border-radius: 5px 5px 0 0;
            margin: -30px -35px 20px -35px;
            font-weight: bold;
            font-size: 18px;
        }
        </style>
        <div class='academic-box'>
        <div class='form-header'>학적정보</div>
    """, unsafe_allow_html=True)

    with st.container():
        
        def make_input_row(label, options, key):
            col1, col2 = st.columns([1.5, 4])
            with col1:
                st.markdown(f"<div style='margin-top: 8px; font-weight: bold; color: #333;'>{label}</div>", unsafe_allow_html=True)
            with col2:
                return st.selectbox(label, options, key=key, label_visibility="collapsed")

        # 광운대학교 전체 단과대 및 학과 맵핑 (학과코드 포함)
        COLLEGE_DEPT_MAP = {
            "선택안함": {"선택안함": ""},
            "전자정보공과대학": {
                "전자공학과": "I020", "전자통신공학과": "I021", "전자융합공학과": "I022",
                "전기공학과": "I023", "전자재료공학과": "I024"
            },
            "인공지능융합대학": {
                "소프트웨어학부": "I040", "컴퓨터정보공학부": "I041", "정보융합학부": "I042", 
                "인공지능학부": "I043", "로봇학부": "I025"
            },
            "공과대학": {
                "건축공학과": "I030", "건축학과": "I031", "화학공학과": "I032", "환경공학과": "I033"
            },
            "자연과학대학": {
                "수학과": "I050", "전자바이오물리학과": "I051", "화학과": "I052", 
                "스포츠융합과학과": "I053", "정보콘텐츠학과": "5080"
            },
            "인문사회과학대학": {
                "국어국문학과": "I060", "영어산업학과": "I061", "미디어커뮤니케이션학부": "I062", 
                "산업심리학과": "I063", "동북아문화산업학부": "I064"
            },
            "정책법학대학": {
                "행정학과": "I070", "법학부": "I071", "국제학부": "I072"
            },
            "경영대학": {
                "경영학부": "I080", "국제통상학부": "I081"
            }
        }
        
        all_depts = ["해당없음"]
        for depts in COLLEGE_DEPT_MAP.values():
            for d in depts.keys():
                if d != "선택안함" and d not in all_depts:
                    all_depts.append(d)

        year = make_input_row("학년", ["1학년", "2학년", "3학년", "4학년", "초과학기"], "year")
        
        college_options = list(COLLEGE_DEPT_MAP.keys())
        college = make_input_row("단과대", college_options, "college")
        
        dept_options = list(COLLEGE_DEPT_MAP[college].keys())
        dept = make_input_row("학과", dept_options, "dept")
        
        double_major = make_input_row("복수전공", all_depts, "double_major")
        minor = make_input_row("부전공", all_depts, "minor")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        if st.button("다음 단계로 (시간표 구성)", use_container_width=True):
            dept_code = COLLEGE_DEPT_MAP[college].get(dept, "I040") if dept != "선택안함" else "I040"
            # 복수전공/부전공 학과코드 조회
            dm_code = ""
            mn_code = ""
            for depts in COLLEGE_DEPT_MAP.values():
                if double_major in depts:
                    dm_code = depts[double_major]
                if minor in depts:
                    mn_code = depts[minor]
            st.session_state.request_data = {
                "deptCode": dept_code,
                "doubleMajorCode": dm_code,
                "minorCode": mn_code,
                "year": year,
                "college": college,
                "department": dept,
                "doubleMajor": double_major,
                "minor": minor
            }
            # 사용자 데이터 저장
            lk = st.session_state._login_key
            if lk:
                if lk not in st.session_state.user_db:
                    st.session_state.user_db[lk] = {}
                st.session_state.user_db[lk]['request_data'] = st.session_state.request_data
            st.session_state.page = 'main_schedule'
            st.rerun()

@st.cache_data
def load_course_names():
    current_dir = os.getcwd()
    catalog_path = os.path.join(current_dir, "data", "output", "courses_2026_1.json").replace("\\", "/")
    try:
        with open(catalog_path, 'r', encoding='utf-8') as f:
            courses = json.load(f)
            names = list(set([c.get('과목명') for c in courses if '과목명' in c]))
            return sorted(names)
    except Exception:
        return ["객체지향프로그래밍", "데이터베이스", "컴퓨터그래픽스", "이산수학", "운영체제", "컴퓨터네트워크"]

@st.cache_data
def load_course_isugubun_map():
    current_dir = os.getcwd()
    catalog_path = os.path.join(current_dir, "data", "output", "courses_2026_1.json").replace("\\", "/")
    isu_map = {}
    try:
        with open(catalog_path, 'r', encoding='utf-8') as f:
            courses = json.load(f)
            for c in courses:
                code = c.get('학정번호', '')
                if code:
                    isu_map[code] = c.get('이수구분', '')
    except Exception:
        pass
    return isu_map

import random

def get_9_liberals(libs, seed_val="default"):
    if not libs:
        return []
    
    rng = random.Random(str(seed_val))
    
    unique_libs = []
    seen_names = set()
    for lib in libs:
        cname = lib.get('courseName', lib.get('과목명', ''))
        if cname not in seen_names:
            seen_names.add(cname)
            unique_libs.append(lib)
            
    rng.shuffle(unique_libs)
    return unique_libs[:9]

# --- 4-3. Phase 3: 메인 시간표 및 추천 화면 ---
def show_main_schedule_page():
    topbar_col, btn_col = st.columns([8, 2])
    with topbar_col:
        st.markdown(f"<div class='top-bar'><span style='font-weight: bold;'>광운대 시간표 도우미</span><span>👤 {st.session_state.request_data.get('year', '2학년')} {st.session_state.student_id}</span></div>", unsafe_allow_html=True)
    with btn_col:
        st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)
        bc1, bc2 = st.columns(2)
        with bc1:
            if st.button("🏠 홈", key="main_home_btn", use_container_width=True):
                st.session_state.page = 'login'
                st.session_state.student_id = ""
                st.rerun()
        with bc2:
            if st.button("🚪 로그아웃", key="logout_btn", use_container_width=True):
                # 현재 데이터 저장 후 초기화
                lk = st.session_state._login_key
                if lk:
                    st.session_state.user_db[lk] = {
                        'request_data': st.session_state.request_data,
                        'skeleton_options': st.session_state.skeleton_options,
                        'filler_options': st.session_state.filler_options,
                        'is_run': st.session_state.is_run,
                    }
                st.session_state.page = 'login'
                st.session_state.student_id = ""
                st.session_state._login_key = ""
                st.session_state.request_data = {}
                st.session_state.skeleton_options = []
                st.session_state.filler_options = []
                st.session_state.is_run = False
                st.rerun()

    left_col, right_col = st.columns([1, 2.5])

    with left_col:
        st.markdown("<div style='background-color: #6C5449; color: white; padding: 10px; border-radius: 5px; font-weight: bold;'>선호조건 (User Preferences)</div>", unsafe_allow_html=True)
        with st.expander("조건 설정", expanded=True):
            min_credit = st.slider("최소 학점", 9, 21, 12)
            max_credit = st.slider("최대 학점", 9, 21, 19)
            avoid_1st = st.checkbox("1교시 기피", value=True)
            day_off = st.selectbox("희망 공강 요일", ["없음", "월", "화", "수", "목", "금"])
            
            all_courses = load_course_names()
            must_courses = st.multiselect("필수 포함 과목", all_courses, default=["객체지향프로그래밍"] if "객체지향프로그래밍" in all_courses else [])

            st.markdown("##### 기피 시간대 ")
            empty_slot_options = []
            days_ko = ["월", "화", "수", "목", "금", "토"]
            for day in days_ko:
                for p in range(1, 10):
                    empty_slot_options.append(f"{day}요일 {p}교시")

            selected_empty_slots = st.multiselect("비우고 싶은 시간대를 선택하세요", empty_slot_options)

        if st.button("✨ 시간표 추천 생성", use_container_width=True):
            if not must_courses:
                st.warning("⚠️ 최소 1개 이상의 필수 포함 과목을 선택해야 시간표를 생성할 수 있습니다.")
            else:
                empty_slots_dict = {}
                for es in selected_empty_slots:
                    day = es[0]
                    period = int(es.split(" ")[1].replace("교시", ""))
                    if day not in empty_slots_dict:
                        empty_slots_dict[day] = []
                    empty_slots_dict[day].append(period)

                empty_slots_payload = [{"요일": day, "교시": sorted(periods)} for day, periods in empty_slots_dict.items()]

                # min_credit는 뼈대 시간표 생성 시 제약으로 작용하여 모든 뼈대를 거부하게 만드므로 0으로 우회
                run_backend_recommendation(0, max_credit, avoid_1st, day_off, must_courses, empty_slots_payload)

        st.markdown("<br><div style='background-color: #6C5449; color: white; padding: 10px; border-radius: 5px; font-weight: bold;'>추천과목 (빈 시간 채움)</div>", unsafe_allow_html=True)

        if st.session_state.is_run:
            # active_skeleton_id가 아직 없으면 첫 번째 스켈레톤으로 초기화
            if not st.session_state.get('active_skeleton_id', ''):
                if st.session_state.skeleton_options:
                    st.session_state.active_skeleton_id = st.session_state.skeleton_options[0].get('scheduleId', 'SKEL-1')

            active_sid = st.session_state.get('active_skeleton_id', '')
            current_filler = st.session_state.skeleton_filler_map.get(
                active_sid, st.session_state.filler_options
            )

            has_double = bool(st.session_state.request_data.get('doubleMajorCode', ''))
            has_minor  = bool(st.session_state.request_data.get('minorCode', ''))

            isu_map = load_course_isugubun_map()
            majors        = []
            double_minors = []
            all_liberals  = []

            for filler in current_filler:
                cat = filler.get('category', '')
                courseCode = filler.get('courseCode', '')
                isu = isu_map.get(courseCode, '')

                if cat == '본전공':
                    if len(majors) < 5:
                        majors.append(filler)
                elif cat in ('복수전공', '부전공'):
                    if len(double_minors) < 5:
                        double_minors.append(filler)
                elif isu == '교선':
                    all_liberals.append(filler)

            def render_filler_card(filler):
                cat  = filler.get('category', '과목')
                name = filler.get('courseName', filler.get('과목명', '과목명'))
                crd  = filler.get('credit',     filler.get('학점', 3))
                prof = filler.get('professor',  filler.get('담당교수', ''))

                time_slots = filler.get('timeSlots', [])
                classrooms = filler.get('classRooms', [])
                time_lines = []
                for idx, t in enumerate(time_slots):
                    day     = t.get('요일', t.get('day', ''))
                    periods = t.get('교시', t.get('periods', []))
                    period_str = f"{min(periods)}~{max(periods)}교시" if periods else ""
                    room_str = ""
                    if classrooms and idx < len(classrooms):
                        cr  = classrooms[idx]
                        bld = cr.get('건물',  cr.get('building', ''))
                        rm  = cr.get('호수',  cr.get('roomNumber', ''))
                        room_str = f" ({bld} {rm})".strip()
                    if day and period_str:
                        time_lines.append(f"{day}요일 {period_str}{room_str}")

                time_html = "<br>".join(
                    [f"<span style='font-size:0.78em;color:#555;'>🕐 {tl}</span>" for tl in time_lines]
                ) if time_lines else ""
                prof_html = f"<span style='font-size:0.8em;color:#666;'>👨‍🏫 {prof}</span><br>" if prof else ""

                st.markdown(
                    f"<div style='background-color:white;padding:10px;border-radius:5px;"
                    f"margin-top:5px;border-left:5px solid #7895A2;'>"
                    f"<small style='color:#7895A2;font-weight:bold;'>{cat}</small><br>"
                    f"<b style='font-size:0.95em;'>{name}</b> "
                    f"<span style='color:#6C5449;font-weight:bold;'>({crd}학점)</span><br>"
                    f"{prof_html}{time_html}</div>",
                    unsafe_allow_html=True
                )

            st.markdown(
                "<div style='margin-top:15px;font-weight:bold;color:#6C5449;font-size:0.95em;'>"
                "▶ 교양 추천 옵션</div>",
                unsafe_allow_html=True
            )
            
            lib_opt_key = f"lib_opt_{active_sid}"
            if lib_opt_key not in st.session_state:
                st.session_state[lib_opt_key] = "옵션 1"
                
            selected_opt = st.radio(
                "교양 조합 선택", 
                ["옵션 1", "옵션 2", "옵션 3"], 
                horizontal=True, 
                key=lib_opt_key,
                label_visibility="collapsed"
            )
            
            libs_9 = get_9_liberals(all_liberals, active_sid)
            active_libs = []
            if libs_9:
                opt_idx = int(selected_opt.split(" ")[1]) - 1
                active_libs = libs_9[opt_idx::3]

            if active_libs:
                for f in active_libs:
                    render_filler_card(f)
            else:
                st.markdown(
                    "<div style='color:#888;font-size:0.85em;margin-top:5px;padding:5px;'>"
                    "빈 시간에 맞는 교양 추천 과목이 없습니다.</div>",
                    unsafe_allow_html=True
                )

    with right_col:
        if st.session_state.is_run:
            if st.session_state.skeleton_options:
                tabs = st.tabs([f"Option {i+1}" for i in range(len(st.session_state.skeleton_options))])
                for i, tab in enumerate(tabs):
                    with tab:
                        skeleton = st.session_state.skeleton_options[i]
                        sid = skeleton.get('scheduleId', f'SKEL-{i+1}')
                        # 이 탭에 해당하는 filler 목록 사용
                        tab_fillers = st.session_state.skeleton_filler_map.get(sid, st.session_state.filler_options)
                        # 좌측 패널 업데이트를 위해 첫 번째 탭을 진입하는 순간 active_skeleton_id 설정
                        if i == 0 and 'active_skeleton_id' not in st.session_state:
                            st.session_state.active_skeleton_id = sid
                        courses_to_render = skeleton.get('courses', []).copy()
                        tc = skeleton.get('totalCredit', 0)
                        mc = skeleton.get('majorCredit', 0)
                        sc = skeleton.get('satisfiedCount', 0)
                        
                        opt_key_tab = f"lib_opt_{sid}"
                        curr_opt = st.session_state.get(opt_key_tab, "옵션 1")
                        
                        isu_map_tab = load_course_isugubun_map()
                        majors_tab = []
                        libs_tab = []
                        other_tab = []
                        for filler in tab_fillers:
                            cat = filler.get('category', '')
                            courseCode = filler.get('courseCode', '')
                            isu = isu_map_tab.get(courseCode, '')
                            
                            if cat in ('본전공', '복수전공', '부전공'):
                                majors_tab.append(filler)
                            elif isu == '교선':
                                libs_tab.append(filler)
                            else:
                                other_tab.append(filler)
                                
                        libs_9_tab = get_9_liberals(libs_tab, sid)
                        active_libs_tab = []
                        if libs_9_tab:
                            opt_idx_tab = int(curr_opt.split(" ")[1]) - 1
                            active_libs_tab = libs_9_tab[opt_idx_tab::3]
                                    
                        reconstructed_fillers = majors_tab + active_libs_tab + other_tab

                        # Python에서 Java가 추천해준 tab_fillers를 이용해 max_credit까지 채움
                        for filler_opt in reconstructed_fillers:
                            course = filler_opt.get('course', {}) if 'course' in filler_opt else filler_opt
                            crd = course.get('credit', course.get('학점', 3))
                            
                            # 시간 충돌 검사
                            def get_periods(c):
                                periods = set()
                                for t in c.get('강의시간', c.get('times', [])):
                                    day = t.get('요일', t.get('day', ''))
                                    ps = t.get('교시', t.get('periods', []))
                                    if not ps:
                                        start = t.get('start', 1)
                                        end = t.get('end', start)
                                        ps = list(range(start, end + 1))
                                    for p in ps:
                                        periods.add((day, p))
                                return periods

                            new_periods = get_periods(course)
                            conflict = False
                            for existing in courses_to_render:
                                if get_periods(existing).intersection(new_periods):
                                    conflict = True
                                    break
                            
                            if not conflict and tc + crd <= max_credit:
                                courses_to_render.append(course)
                                tc += crd
                                if course.get('isMajor', False) or filler_opt.get('category') in ['본전공', '복수전공', '부전공']:
                                    mc += crd
                            
                            if tc >= max_credit:
                                break
                        
                        st.caption(f"총 {tc}학점 / 전공 {mc}학점 조합 (만족된 제약조건: {sc}개)")
                        render_timetable_grid(courses_to_render)
                        
                        # 이 탭의 추천 과목을 좌측 패널에 반영하는 버튼
                        if st.button(f"📋 이 시간표 추천 과목 보기", key=f"show_filler_{sid}"):
                            st.session_state.active_skeleton_id = sid
                            st.rerun()
            else:
                st.warning("⚠️ 설정한 조건에 맞는 시간표 조합을 찾을 수 없습니다. 조건을 완화해보세요.")
        else:
            st.info("👈 좌측의 '시간표 추천 생성' 버튼을 누르면 자바 알고리즘이 실행되어 결과를 계산합니다.")

# --- 5. 백엔드(Java) 연동 ---
def _call_java(payload: dict) -> dict | None:
    """Java 백엔드를 호출하고 리스폰스 dict를 반환. 실패 시 None."""
    try:
        with open('request.json', 'w', encoding='utf-8') as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        cmd = ["java", "-cp", ".;../../lib/gson-2.10.1.jar", "Main", "--mode", "json", "../../request.json"]
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='cp949', errors='replace', cwd="algorithm/src")
        if result.returncode == 0 and result.stdout.strip():
            out_str = result.stdout.strip()
            start_idx = out_str.find('{')
            if start_idx != -1:
                out_str = out_str[start_idx:]
            return json.loads(out_str)
        return None
    except Exception:
        return None

def run_backend_recommendation(min_c, max_c, avoid_1, day_off, courses, empty_slots_payload):
    st.session_state.is_run = True
    current_dir = os.getcwd()
    catalog_path = os.path.join(current_dir, "data", "output", "courses_2026_1.json").replace("\\", "/")
    
    base_rec = {
        "catalogPath": catalog_path,
        "deptCode": st.session_state.request_data.get('deptCode', 'I040'),
        "doubleMajorDeptCode": st.session_state.request_data.get('doubleMajorCode', ''),
        "minorDeptCode": st.session_state.request_data.get('minorCode', ''),
        "selectedCourseNames": courses,
        "minCredit": min_c,
        "maxCredit": max_c,
        "avoidFirstPeriod": avoid_1,
        "dayOff": day_off if day_off != "없음" else "",
        "emptySlots": empty_slots_payload
    }

    # 1단계: 스켈레턴 생성 (선택 없이)
    payload_skel = {"recommendation": base_rec}
    resp_skel = _call_java(payload_skel)

    if resp_skel is None:
        st.error("알고리즘 실행 오류가 발생했습니다.")
        st.session_state.skeleton_options = []
        st.session_state.skeleton_filler_map = {}
        return
    if resp_skel.get("status") == "ERROR":
        st.error(f"알고리즘 오류: {resp_skel.get('message')}")
        st.session_state.skeleton_options = []
        st.session_state.skeleton_filler_map = {}
        return

    skeletons = resp_skel.get('skeletonOptions', [])[:5]
    st.session_state.skeleton_options = skeletons

    # 2단계: 각 스켈레턴별 Filler 계산
    filler_map = {}
    with st.spinner("추천 과목 가져오는 중..."):
        for skel in skeletons:
            sid = skel.get('scheduleId', '')
            if not sid:
                continue
            payload_filler = {
                "recommendation": base_rec,
                "selection": {"scheduleId": sid, "addedCourseCodes": []}
            }
            resp_f = _call_java(payload_filler)
            if resp_f and resp_f.get('fillerOptions'):
                filler_map[sid] = resp_f['fillerOptions']
            else:
                filler_map[sid] = []

    st.session_state.skeleton_filler_map = filler_map
    # 하위 호환성: 첫 번째 스켈레턴 필러를 filler_options에도 할당
    first_sid = skeletons[0].get('scheduleId', '') if skeletons else ''
    st.session_state.filler_options = filler_map.get(first_sid, [])

    # 세션 저장
    lk = st.session_state._login_key
    if lk:
        if lk not in st.session_state.user_db:
            st.session_state.user_db[lk] = {}
        st.session_state.user_db[lk]['skeleton_options'] = skeletons
        st.session_state.user_db[lk]['skeleton_filler_map'] = filler_map
        st.session_state.user_db[lk]['filler_options'] = st.session_state.filler_options
        st.session_state.user_db[lk]['is_run'] = True

# --- 6. 시간표 그리드 렌더링 함수 ---
def render_timetable_grid(courses):
    days = ["Mon", "Tue", "Wed", "Thurs", "Fri", "Sat"]
    day_map_ko_to_en = {"월": "Mon", "화": "Tue", "수": "Wed", "목": "Thurs", "금": "Fri", "토": "Sat"}
    
    header_height = 45 
    row_height = 65    
    col_width = 50     
    
    html = f"<table style='width: 100%; border-collapse: collapse; background-color: #E6E2DD; text-align: center; table-layout: fixed; margin: 0; padding: 0;'>"
    html += f"<tr style='background-color: #6C5449; color: white; height: {header_height}px; max-height: {header_height}px;'>"
    html += f"<th style='width: {col_width}px; border: 1px solid #D3C9C1; box-sizing: border-box; padding: 0;'>교시</th>"
    for d in days: 
        html += f"<th style='border: 1px solid #D3C9C1; box-sizing: border-box; padding: 0;'>{d}</th>"
    html += "</tr>"
    
    for period in range(1, 10): # 9교시까지 표시
        html += f"<tr style='height: {row_height}px; max-height: {row_height}px; min-height: {row_height}px;'><td style='background-color: #6C5449; color: white; border: 1px solid #D3C9C1; box-sizing: border-box; padding: 0;'>{period}</td>"
        for _ in days: html += "<td style='border: 1px solid #D3C9C1; box-sizing: border-box; padding: 0;'></td>"
        html += "</tr>"
    html += "</table>"
    
    blocks_html = ""
    colors = ["#7895A2", "#A27878", "#78A282", "#A29778", "#8A78A2", "#A28478", "#6C5449"]
    
    for i, course in enumerate(courses):
        # 자바 Course.java의 JSON 직렬화 키 매핑
        c_name = course.get('과목명', course.get('courseName', '알 수 없음'))
        color = colors[i % len(colors)]
        
        # 강의시간 파싱
        times = course.get('강의시간', course.get('times', []))
        classrooms = course.get('강의실', course.get('classRooms', []))
        default_room = course.get('classroom', '미정')

        for t_idx, t in enumerate(times):
            day_str_ko = t.get('요일', t.get('day', ''))
            day_str = day_map_ko_to_en.get(day_str_ko, day_str_ko)
            
            # 강의실은 강의시간과 1:1 인덱스 매칭을 우선 적용
            classroom_name = default_room
            if classrooms and isinstance(classrooms, list) and t_idx < len(classrooms):
                cr = classrooms[t_idx]
                building = cr.get('건물', '')
                room = cr.get('호수', '')
                cr_name = f"{building} {room}".strip()
                if cr_name:
                    classroom_name = cr_name
            
            if not classroom_name or classroom_name == ' ':
                classroom_name = '미정'
            
            if day_str not in days:
                continue
                
            day_idx = days.index(day_str)
            
            periods = t.get('교시', t.get('periods', []))
            if periods and isinstance(periods, list):
                start_p = min(int(p) for p in periods)
                end_p = max(int(p) for p in periods)
            else:
                start_p = int(t.get('start', 1))
                end_p = int(t.get('end', start_p))
            
            top = header_height + (start_p - 1) * row_height
            height = (end_p - start_p + 1) * row_height
            
            left = f"calc({col_width}px + ((100% - {col_width}px) / 6) * {day_idx})"
            width = f"calc((100% - {col_width}px) / 6)"
            
            blocks_html += f"<div style='position: absolute; top: {top}px; left: {left}; width: {width}; height: {height}px; padding: 0px; box-sizing: border-box; z-index: 10;'><div style='width: 100%; height: 100%; background-color: {color}; color: white; border-radius: 0px; font-size: 0.85em; font-weight: bold; box-shadow: inset 0 0 0 1px rgba(0,0,0,0.1); display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; line-height: 1.3; padding: 5px; overflow: hidden; word-break: keep-all;'><span>{c_name}</span><span style='font-size: 0.8em; font-weight: normal; margin-top: 4px; opacity: 0.9;'>{classroom_name}</span></div></div>"
            
    st.markdown(f"<div style='position: relative; margin-top: 10px; width: 100%;'>{html}{blocks_html}</div>", unsafe_allow_html=True)

# --- 메인 라우터 ---
def main():
    apply_custom_theme()
    if st.session_state.page == 'login':
        show_login_page()
    elif st.session_state.page == 'academic_info':
        show_academic_info_page()
    elif st.session_state.page == 'main_schedule':
        show_main_schedule_page()

if __name__ == "__main__":
    main()
