import streamlit as st
import json
from datetime import datetime
from supabase import create_client

st.set_page_config(page_title="LAW:WAY | 생활법률 도우미", page_icon="⚖️", layout="centered")

# LAW:WAY - 대학생 생활법률 안내 프로토타입
# 실제 법률 자문이 아닌 일반적인 정보 안내용 시연 서비스입니다.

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

DISCLAIMER = (
    "이 사이트는 수업 과제를 위한 모의 서비스이며, 일반적인 정보 제공을 목적으로 합니다. "
    "실제 사건의 법률 판단이나 결과를 보장하지 않습니다. "
    "익명 공개 게시판이므로 이름, 전화번호, 계좌번호, 주소, 학교·직장명 등 "
    "개인을 알아볼 수 있는 정보와 비밀번호는 입력하지 마세요."
)


def get_supabase():
    """Streamlit Cloud Secrets에 저장한 공개용 Supabase URL/key로 연결합니다."""
    url = st.secrets.get("SUPABASE_URL", "")
    key = st.secrets.get("SUPABASE_KEY", "")
    if not url or not key:
        return None
    return create_client(url, key)


def load_records(client):
    """Supabase의 cases 테이블에서 JSONB 사건 기록을 불러옵니다."""
    response = (
        client.table("cases")
        .select("id, case_data, created_at")
        .order("created_at", desc=True)
        .execute()
    )

    records = []
    for row in response.data or []:
        record = row.get("case_data") or {}
        record["id"] = row.get("id")
        record["created_at"] = row.get("created_at")
        records.append(record)

    return records


def save_record(client, record):
    """사건 기록 전체를 cases 테이블의 case_data(JSONB) 열에 저장합니다."""
    client.table("cases").insert({"case_data": record}).execute()


try:
    supabase = get_supabase()
except Exception as e:
    supabase = None
    st.error(f"Supabase 연결 설정을 확인해 주세요: {e}")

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

if supabase is None:
    st.warning(
        "공동 사건 저장 기능을 사용하려면 Supabase 연결 설정이 필요합니다. "
        "Supabase 프로젝트와 Streamlit Secrets 설정을 확인해 주세요."
    )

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
            if supabase is None:
                st.error("아직 Supabase가 연결되지 않았어요. 연결 설정 후 다시 저장해 주세요.")
            else:
                try:
                    record = dict(current)
                    record["done"] = completed
                    save_record(supabase, record)
                    del st.session_state.current_case
                    st.success("익명 사건 기록을 공동 데이터베이스에 저장했어요!")
                    st.rerun()
                except Exception as e:
                    st.error(f"저장하지 못했어요. Supabase 테이블과 권한 설정을 확인해 주세요. 오류: {e}")

elif page == "이전 사건 기록":
    st.header("📁 이전 사건 기록")
    st.caption("모든 사용자가 등록한 익명 사건 기록을 함께 확인할 수 있습니다.")

    if supabase is None:
        st.info("Supabase 연결을 완료하면 전체 사용자의 사건 기록이 여기에 표시됩니다.")
        records = []
    else:
        try:
            records = load_records(supabase)
        except Exception as e:
            records = []
            st.error(f"사건 목록을 불러오지 못했어요. 테이블과 읽기 권한을 확인해 주세요. 오류: {e}")

    st.metric("공동 사건 기록 수", len(records))

    if not records:
        st.info("아직 등록된 사건이 없습니다. '새 민원 접수'에서 첫 사건을 등록해 보세요.")
    else:
        for idx, record in enumerate(records, 1):
            case_type_value = record.get("case_type", "기타")
            case = CASES.get(case_type_value, {"checklist": []})
            total = len(case["checklist"])
            done_list = record.get("done") or []
            done_count = len(done_list)
            created = record.get("created_at", "")
            if created:
                try:
                    created = datetime.fromisoformat(created.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d %H:%M")
                except Exception:
                    pass
            progress_percent = int(done_count / total * 100) if total else 0

            with st.expander(f"{idx}. {case_type_value} · {created} · 진행률 {progress_percent}%"):
                for key, value in (record.get("details") or {}).items():
                    st.write(f"**{key}:** {value}")
                if record.get("description"):
                    st.write(record["description"])
                st.write(f"완료한 체크리스트: {done_count}/{total}")
                if done_list:
                    for item in done_list:
                        st.write(f"☑️ {item}")
                st.caption("익명으로 등록된 공동 사건 기록입니다.")

    st.divider()
    if supabase is not None:
        st.download_button(
            "전체 사건 기록 JSON 파일 다운로드",
            json.dumps(records, ensure_ascii=False, indent=2, default=str),
            file_name="law_way_shared_records.json",
            mime="application/json",
            use_container_width=True,
        )

st.divider()
st.caption("LAW:WAY · 수업 과제용 프로토타입 | 실제 민원 접수 기관과 연결된 서비스가 아닙니다.")
