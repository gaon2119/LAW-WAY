import streamlit as st
import json
from datetime import datetime
from pathlib import Path

st.set_page_config(page_title="LAW:WAY | 생활법률 도우미", page_icon="⚖️", layout="centered")

# -----------------------------
# LAW:WAY - 대학생 생활법률 안내 프로토타입
# 실제 법률 자문이 아닌 일반적인 정보 안내용 시연 서비스입니다.
# -----------------------------

CASES = {
    "아르바이트 임금 체불": {
        "summary": "일한 만큼의 임금을 받지 못했거나, 약속한 날짜에 임금이 지급되지 않은 상황입니다.",
        "questions": [
            ("일한 기간", "예: 2026년 11월 1일 ~ 11월 30일"),
            ("받지 못한 임금(대략)", "예: 350,000원"),
            ("사업주와 임금 지급에 관해 연락한 적이 있나요?", None),
        ],
        "solutions": [
            "근무 날짜와 시간을 먼저 정리하고, 근로계약서·급여명세서·출퇴근 기록을 확보합니다.",
            "사업주에게 미지급 임금과 지급 요청 내용을 문자 등 기록이 남는 방식으로 전달합니다.",
            "해결되지 않으면 고용노동부 상담 또는 관할 노동관서에 임금체불 진정을 검토할 수 있습니다.",
        ],
        "evidence": ["근로계약서 또는 근무 조건을 확인할 수 있는 자료", "급여명세서·통장 입금 내역", "출퇴근 기록·근무표", "사업주와 주고받은 문자·메신저"],
        "agencies": [
            ("고용노동부 고객상담센터", "1350", "임금체불 관련 상담과 절차 안내를 받을 수 있습니다.", "고용노동부 상담 및 관할 노동관서 안내가 필요할 때", "https://www.moel.go.kr"),
            ("노동포털", "온라인 민원", "노동 관련 민원 신청과 진행 상황 확인에 이용할 수 있습니다.", "온라인으로 진정 등 민원을 확인하거나 신청할 때", "https://labor.moel.go.kr"),
        ],
        "checklist": ["근무 기간과 실제 근무시간 정리하기", "임금 및 미지급 금액 계산하기", "근로계약서·급여명세서 등 자료 모으기", "사업주에게 지급 요청 기록 남기기", "고용노동부 상담 또는 진정 절차 확인하기"],
    },
    "중고거래 사기": {
        "summary": "물건을 보내지 않거나, 대금을 받은 뒤 연락을 끊는 등 거래 과정에서 피해가 발생한 상황입니다.",
        "questions": [
            ("거래 플랫폼", "예: 당근, 번개장터, 중고나라"),
            ("피해 금액(대략)", "예: 120,000원"),
            ("판매자와 연락이 가능한가요?", None),
        ],
        "solutions": [
            "판매자와의 대화, 게시글, 계좌번호, 송금 내역 등 거래 자료를 삭제하지 말고 보관합니다.",
            "플랫폼 고객센터에 거래 신고를 하고 게시글·계정 관련 조치를 문의합니다.",
            "사기 피해가 의심되면 경찰청 사이버범죄 신고시스템(ECRM) 또는 가까운 경찰관서를 통해 신고 절차를 확인합니다.",
        ],
        "evidence": ["판매 게시글 및 판매자 프로필 캡처", "채팅·문자 대화 전체", "이체확인증 또는 송금 내역", "판매자 계좌번호·전화번호 등 거래 정보", "택배 운송장 및 배송 관련 자료(있는 경우)"],
        "agencies": [
            ("경찰청 사이버범죄 신고시스템(ECRM)", "온라인 신고", "사이버 사기 등 관련 신고 절차와 안내를 확인할 수 있습니다.", "온라인 거래 사기 피해 신고를 진행하려 할 때", "https://ecrm.police.go.kr"),
            ("경찰민원 안내", "182", "경찰 민원 및 신고 관련 안내를 받을 수 있습니다.", "신고 방법이나 관할 경찰관서 안내가 필요할 때", "https://www.police.go.kr"),
            ("거래 플랫폼 고객센터", "앱 내 고객센터", "거래 신고, 계정 및 게시글 관련 조치를 문의할 수 있습니다.", "거래가 이루어진 플랫폼에 피해 사실을 알릴 때", ""),
        ],
        "checklist": ["판매 게시글과 판매자 정보 저장하기", "채팅 및 문자 대화 보관하기", "송금 내역과 계좌정보 저장하기", "거래 플랫폼에 신고하기", "ECRM 또는 경찰관서 신고 절차 확인하기"],
    },
    "금전 대여 분쟁": {
        "summary": "지인 등에게 돈을 빌려주었지만 약속한 날짜에 돌려받지 못한 상황입니다.",
        "questions": [
            ("빌려준 시기", "예: 2026년 9월"),
            ("빌려준 금액(대략)", "예: 500,000원"),
            ("상대방과 연락이 가능한가요?", None),
        ],
        "solutions": [
            "돈을 빌려준 사실과 반환 약속을 확인할 수 있는 자료를 정리합니다.",
            "상대방에게 금액과 반환 기한을 명확히 적어 상환을 요청하고 기록을 보관합니다.",
            "대화와 송금 내역 등을 토대로 대한법률구조공단 등에서 법률상담 및 절차를 확인할 수 있습니다.",
        ],
        "evidence": ["계좌이체 내역 또는 현금 전달 자료", "차용증이나 변제 약속 자료", "돈을 빌려달라고 하거나 갚겠다고 한 대화", "일부 변제 내역(있는 경우)"],
        "agencies": [
            ("대한법률구조공단", "132", "법률상담과 법률구조 제도에 관한 안내를 받을 수 있습니다.", "반환 청구 등 법적 절차를 상담하고 싶을 때", "https://www.klac.or.kr"),
        ],
        "checklist": ["빌려준 날짜와 금액 정리하기", "송금 내역 및 차용 관련 대화 저장하기", "상대방에게 반환 요청 기록 남기기", "반환 기한과 답변 정리하기", "대한법률구조공단 등 법률상담 확인하기"],
    },
}

DISCLAIMER = "이 사이트는 수업 과제를 위한 모의 서비스이며, 일반적인 정보 제공을 목적으로 합니다. 실제 사건의 법률 판단이나 결과를 보장하지 않습니다. 주민등록번호, 계좌 비밀번호 등 민감한 개인정보는 입력하지 마세요."

if "records" not in st.session_state:
    st.session_state.records = []
if "page" not in st.session_state:
    st.session_state.page = "새 민원 접수"

st.markdown("""
<style>
.stApp {background: #f3f6fb;}
.block-container {max-width: 820px; padding-top: 2rem; padding-bottom: 3rem;}
.hero {background: linear-gradient(120deg,#0d274d,#1949a5); padding: 28px; border-radius: 22px; color: white; margin-bottom: 18px;}
.hero h1 {color:white; margin:0; font-size:2.15rem;}
.hero p {color:#dce8ff; margin:8px 0 0 0;}
.step {background:#102e59;color:white;padding:13px 17px;border-radius:14px;font-weight:700;margin:8px 0;}
.note {background:#fff7df;border:1px solid #efb52e;border-left:6px solid #efb52e;padding:15px;border-radius:12px;color:#674900;}
.panel {background:white;border:1px solid #d9e2ef;border-radius:18px;padding:20px;margin:12px 0;}
.small {color:#64748b;font-size:0.9rem;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>⚖️ LAW:WAY</h1>
  <p>대학생을 위한 생활법률 문제 해결 서비스</p>
  <p>민원 접수부터 해결 정보와 관련 기관 안내까지, 한곳에서 시작하세요.</p>
</div>
""", unsafe_allow_html=True)
st.markdown(f'<div class="note">⚠️ {DISCLAIMER}</div>', unsafe_allow_html=True)

page = st.radio("메뉴", ["새 민원 접수", "이전 사건 기록"], horizontal=True, label_visibility="collapsed")

if page == "새 민원 접수":
    st.header("민원 접수 대시보드")
    st.caption("3단계에 걸쳐 모의 민원을 접수하고, 상황에 맞는 해결 정보와 체크리스트를 확인합니다.")
    st.markdown('<div class="step">1단계 · 사건 분류 및 내용 입력</div>', unsafe_allow_html=True)

    case_type = st.selectbox("어떤 문제를 겪고 있나요?", list(CASES.keys()))
    case = CASES[case_type]
    st.info(case["summary"])

    with st.form("case_form"):
        st.subheader("내용 기재 및 확인")
        details = {}
        for label, placeholder in case["questions"]:
            if placeholder is None:
                details[label] = st.selectbox(label, ["선택해 주세요", "네", "아니요", "잘 모르겠어요"])
            else:
                details[label] = st.text_input(label, placeholder=placeholder)
        description = st.text_area("추가로 설명하고 싶은 내용", placeholder="언제, 어디서, 어떤 일이 있었는지 간단히 적어주세요.")
        submitted = st.form_submit_button("모의 민원 내용 확인하기", use_container_width=True)

    if submitted:
        st.session_state.current_case = {
            "case_type": case_type,
            "details": details,
            "description": description,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "done": [],
        }

    if "current_case" in st.session_state:
        current = st.session_state.current_case
        selected = CASES[current["case_type"]]
        st.markdown('<div class="step">2단계 · 해결 방법 및 관련 기관 확인</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("🧭 기본 대응 방법")
        for i, item in enumerate(selected["solutions"], 1):
            st.write(f"**{i}.** {item}")
        st.subheader("📎 준비하면 좋은 증거 자료")
        for item in selected["evidence"]:
            st.write(f"• {item}")
        st.subheader("🏛️ 관련 기관 안내")
        for name, phone, desc, when, url in selected["agencies"]:
            st.markdown(f"**{name}**")
            st.write(f"연락 방법: {phone}")
            st.write(desc)
            st.caption(f"이용 시점: {when}")
            if url:
                st.link_button("기관 홈페이지 열기", url)
            st.divider()
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="step">3단계 · 해결 체크리스트</div>', unsafe_allow_html=True)
        st.caption("각 항목을 완료하면 진행률이 자동으로 바뀝니다.")
        completed = []
        for i, item in enumerate(selected["checklist"]):
            if st.checkbox(item, key=f"{current['case_type']}_{i}"):
                completed.append(item)
        progress = len(completed) / len(selected["checklist"])
        st.progress(progress)
        st.write(f"진행률: **{int(progress*100)}%** ({len(completed)}/{len(selected['checklist'])})")

        if st.button("이 사건 기록 저장하기", type="primary", use_container_width=True):
            record = dict(current)
            record["done"] = completed
            st.session_state.records.append(record)
            del st.session_state.current_case
            st.success("이 브라우저 세션의 사건 기록에 저장했어요. '이전 사건 기록'에서 확인할 수 있습니다.")
            st.rerun()

elif page == "이전 사건 기록":
    st.header("📁 이전 사건 기록")
    st.caption("기록은 현재 접속 세션에 보관됩니다. 파일로 내려받아 나중에 다시 불러올 수 있습니다.")
    if not st.session_state.records:
        st.info("아직 저장된 사건이 없습니다. '새 민원 접수'에서 사건을 진행해 보세요.")
    else:
        for idx, record in enumerate(reversed(st.session_state.records), 1):
            case = CASES[record["case_type"]]
            total = len(case["checklist"])
            done = len(record.get("done", []))
            with st.expander(f"{idx}. {record['case_type']} · {record['created_at']} · 진행률 {int(done/total*100)}%"):
                for key, value in record["details"].items():
                    st.write(f"**{key}:** {value}")
                if record.get("description"):
                    st.write(record["description"])
                st.write(f"완료한 체크리스트: {done}/{total}")
    st.divider()
    export_data = json.dumps(st.session_state.records, ensure_ascii=False, indent=2)
    st.download_button("사건 기록 JSON 파일 다운로드", export_data, file_name="law_way_records.json", mime="application/json", use_container_width=True)
    uploaded = st.file_uploader("이전에 다운로드한 사건 기록 불러오기", type=["json"])
    if uploaded is not None:
        try:
            imported = json.load(uploaded)
            if isinstance(imported, list):
                st.session_state.records.extend(imported)
                st.success("기록을 불러왔습니다.")
                st.rerun()
            else:
                st.error("올바른 LAW:WAY 기록 파일이 아닙니다.")
        except Exception:
            st.error("파일을 읽지 못했습니다. JSON 파일을 확인해 주세요.")

st.divider()
st.caption("LAW:WAY · 수업 과제용 프로토타입 | 실제 민원 접수 기관과 연결된 서비스가 아닙니다.")
