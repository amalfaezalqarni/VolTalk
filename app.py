"""فولتوك VolTalk — مجتمع التطوع الذكي.

نقطة تشغيل التطبيق:  streamlit run app.py
"""
from __future__ import annotations

import streamlit as st
from PIL import Image

from voltalk import state as S
from voltalk.components import ICON_EMOJI, avatar, esc, md, messages_page, notifications_page, settings_common, type_label
from voltalk.styles import ASSETS, inject, logo_html
from voltalk.views import auth, company, org, vol_home, vol_matching, vol_opps, vol_profile, vol_reels

st.set_page_config(
    page_title="فولتوك VolTalk — مجتمع التطوع الذكي",
    page_icon=Image.open(ASSETS / "mark.webp"),
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# قوائم التنقل لكل نوع حساب (صلاحيات منفصلة)
# ----------------------------------------------------------------------------
NAV = {
    "volunteer": [
        ("home", "الرئيسية", ":material/home:", vol_home.render),
        ("profile", "ملفي الشخصي", ":material/person:", vol_profile.render),
        ("reels", "الريلز", ":material/smart_display:", vol_reels.render),
        ("matching", "المطابقة الذكية", ":material/auto_awesome:", vol_matching.render),
        ("opportunities", "الفرص التطوعية", ":material/volunteer_activism:", vol_opps.render),
        ("saved", "المحفوظات", ":material/bookmark:", vol_opps.saved_page),
        ("notifications", "الإشعارات", ":material/notifications:", notifications_page),
        ("messages", "الرسائل", ":material/chat:", messages_page),
        ("settings", "الإعدادات", ":material/settings:", settings_common),
    ],
    "org": [
        ("org_dashboard", "لوحة القيادة", ":material/dashboard:", org.dashboard),
        ("org_opps", "الفرص التطوعية", ":material/event_note:", org.opportunities),
        ("org_requests", "طلبات المتطوعين", ":material/group_add:", org.requests),
        ("org_matching", "المطابقة الذكية", ":material/auto_awesome:", org.matching),
        ("org_posts", "المنشورات", ":material/campaign:", org.posts),
        ("org_profile", "الملف التعريفي", ":material/apartment:", org.profile),
        ("org_notifications", "الإشعارات", ":material/notifications:", notifications_page),
        ("org_messages", "الرسائل", ":material/chat:", messages_page),
        ("org_settings", "الإعدادات", ":material/settings:", settings_common),
    ],
    "company": [
        ("co_overview", "نظرة عامة", ":material/insights:", company.overview),
        ("co_profile", "الملف التعريفي", ":material/business:", company.profile),
        ("co_initiatives", "المبادرات والجمعيات", ":material/travel_explore:", company.initiatives),
        ("co_sponsorship", "فرص الدعم والرعاية", ":material/handshake:", company.sponsorship),
        ("co_supported", "المبادرات المدعومة", ":material/account_balance_wallet:", company.supported),
        ("co_impact", "الأثر الاجتماعي", ":material/eco:", company.impact),
        ("co_posts", "الإعلانات", ":material/campaign:", company.posts),
        ("co_notifications", "الإشعارات", ":material/notifications:", notifications_page),
        ("co_messages", "الرسائل", ":material/chat:", messages_page),
        ("co_settings", "الإعدادات", ":material/settings:", settings_common),
    ],
}
# صفحات فرعية لا تظهر في القائمة لكنها متاحة للدور
EXTRA = {
    "volunteer": {"org_view": vol_opps.org_view},
    "org": {"org_view": vol_opps.org_view},
    "company": {"org_view": vol_opps.org_view},
}
# توحيد أسماء الصفحات المشتركة بين الأدوار (الإشعارات تحمل اسم الصفحة العام)
ALIASES = {
    "org": {"notifications": "org_notifications", "messages": "org_messages", "settings": "org_settings", "home": "org_dashboard", "profile": "org_profile"},
    "company": {"notifications": "co_notifications", "messages": "co_messages", "settings": "co_settings", "home": "co_overview", "profile": "co_profile"},
    "volunteer": {"org_dashboard": "home", "co_overview": "home"},
}


def sidebar(me: dict, nav: list, page: str) -> None:
    with st.sidebar:
        md(f'<div class="side-logo">{logo_html(132)}</div>')
        for pid, label, icon, _ in nav:
            badge = 0
            if pid.endswith("notifications"):
                badge = S.unread_notifs()
            elif pid.endswith("messages"):
                badge = S.unread_msgs()
            st.button(label + (f"  ·  {badge}" if badge else ""), key=f"nav_{pid}", icon=icon, on_click=S.go, args=(pid,),
                      type="primary" if pid == page else "secondary", use_container_width=True)
        role_line = {"volunteer": f"{type_label(me)} · {S.rank_of(S.total_hours(me['id']))[0]}",
                     "org": "جهة موثقة · " + me.get("city", ""), "company": "شريك المسؤولية الاجتماعية"}[me["type"]]
        md(f'<div class="side-sep"></div><div class="side-me">{avatar(me, 38)}<div style="min-width:0"><b>{esc(me["name"])}</b><small>{esc(role_line)}</small></div></div>')
        c = st.columns(2)
        c[0].button("English", key="lang_en", icon=":material/language:", use_container_width=True,
                    on_click=S.toast, args=("الواجهة الإنجليزية ضمن المرحلة القادمة من التطوير", "🌐"))
        c[1].button("خروج", key="logout", icon=":material/logout:", on_click=S.logout, use_container_width=True)
        md('<div class="side-note">نموذج تجريبي ببيانات وهمية · لا يوجد ربط رسمي مع المنصة الوطنية للعمل التطوعي.</div>')


def main() -> None:
    inject()
    S.init()
    S.flush_toasts()
    me = S.me()
    if not me:
        auth.render()
        S.flush_toasts()
        return
    role = me["type"]
    nav = NAV[role]
    pages = {pid: fn for pid, _, _, fn in nav} | EXTRA[role]
    page = st.session_state.page
    page = ALIASES[role].get(page, page)
    if page not in pages:
        page = nav[0][0]
    st.session_state.page = page
    sidebar(me, nav, page)
    pages[page]()
    S.flush_toasts()


main()
