"""Integracja analizy FMS Quick Screen z kontem użytkownika."""
import json, tempfile
from pathlib import Path
import streamlit as st
import fms_analyzer as analyzer
import criteria, llm_evaluator
import database as db

def render_fms_analysis(user):
    if not user:
        st.info("Zaloguj się, aby przeprowadzić analizę i zapisać ją w historii.")
        return
    st.header("Analiza ruchu – FMS Quick Screen")
    keys=list(criteria.EXERCISES.keys())
    labels={k:f"{criteria.EXERCISES[k]['icon']} {criteria.EXERCISES[k]['name']} ({criteria.EXERCISES[k]['name_en']})" for k in keys}
    selected=st.selectbox("Wybierz ćwiczenie", keys, format_func=lambda k: labels[k], key="fms_exercise")
    ex=criteria.get_exercise(selected)
    with st.expander("Wytyczne dotyczące nagrania", expanded=True):
        for tip in criteria.GENERAL_RECORDING_TIPS: st.write("• "+tip)
        for tip in ex.get('guidelines', []): st.write("• "+tip)
    st.subheader("A. Widok z boku")
    sag=st.file_uploader("Film w płaszczyźnie strzałkowej", type=['mp4','avi','mov','mkv'], key="fms_sag")
    side_label=st.radio("Strona bliżej kamery", ['Lewa','Prawa'], horizontal=True)
    st.subheader("B. Widok z przodu")
    front=st.file_uploader("Film w płaszczyźnie czołowej", type=['mp4','avi','mov','mkv'], key="fms_front")
    heel=st.radio("Podkładka pod piętami?", ['Bez podkładki','Z podkładką (ok. 5 cm)'])
    pain=st.radio("Czy wystąpił ból?", ['Nie','Tak'])
    max_size=20*1024*1024
    if sag and sag.size>max_size: st.error("Film z boku przekracza limit 20 MB.")
    if front and front.size>max_size: st.error("Film z przodu przekracza limit 20 MB.")
    if st.button("Rozpocznij analizę", type="primary", disabled=not(sag and front) or (sag and sag.size>max_size) or (front and front.size>max_size)):
        uid=int(user['id'])
        tmp_files=[]
        try:
            with tempfile.TemporaryDirectory() as td:
                sp=Path(td)/('sag'+Path(sag.name).suffix.lower()); fp=Path(td)/('front'+Path(front.name).suffix.lower())
                sp.write_bytes(sag.getvalue()); fp.write_bytes(front.getvalue())
                with st.spinner("Analiza MediaPipe obu nagrań..."):
                    sr=analyzer.analyze_video(str(sp), 'sagittal', side='left' if side_label=='Lewa' else 'right')
                    fr=analyzer.analyze_video(str(fp), 'frontal')
                metadata={'exercise_name':f"{ex['name']} ({ex['name_en']})",'heel_pad':heel.startswith('Z'),'pain':pain=='Tak','side':'left' if side_label=='Lewa' else 'right','side_label':side_label}
                results=analyzer.build_results_json(sr,fr,metadata)
                with st.spinner("Ocena jakości przez Gemini (jeśli skonfigurowano klucz)..."):
                    try: secrets=st.secrets
                    except Exception: secrets=None
                    llm=llm_evaluator.evaluate_squat(results,ex,secrets=secrets)
                # Store both source videos in the user's upload area; names are generated server-side.
                sag_name=db.store_video(uid, ex['name']+' – widok z boku', sag.name, sag.getvalue(), 'FMS', sr.rep_count)
                try: front_name=db.store_video(uid, ex['name']+' – widok z przodu', front.name, front.getvalue(), 'FMS', fr.rep_count)
                except Exception: (Path(db.UPLOAD_DIR)/sag_name).unlink(missing_ok=True); raise
                analysis_id=db.save_fms_analysis(uid, ex['name'], sag_name, front_name, results, llm)
            st.success(f"Analiza zapisana w historii konta (ID analizy: {analysis_id}).")
            st.subheader("Ocena LLM")
            if llm['status']=='ok': st.success(llm['text'])
            elif llm['status']=='offline': st.warning(llm['text'])
            else: st.error(llm['text'])
            st.subheader("Wyniki biomechaniczne")
            c1,c2=st.columns(2); c1.metric("Powtórzenia – bok",sr.rep_count); c2.metric("Powtórzenia – przód",fr.rep_count)
            for title,res,plane in [("Widok z boku",sr,'sagittal'),("Widok z przodu",fr,'frontal')]:
                st.markdown('#### '+title)
                if res.avg_parameters: st.json(res.avg_parameters)
                else: st.warning("Nie wykryto wystarczających danych sylwetki.")
            st.download_button("Pobierz wynik JSON", json.dumps({'analysis_id':analysis_id,'user_id':uid,'results':results,'llm':llm},ensure_ascii=False,indent=2), file_name=f"fms_analysis_{analysis_id}.json", mime='application/json')
        except Exception as exc:
            st.error(f"Analiza nie powiodła się: {exc}")

def render_fms_history(user):
    if not user: st.info("Zaloguj się, aby zobaczyć historię."); return
    st.header("Historia analiz FMS")
    rows=db.get_user_fms_analyses(int(user['id']))
    if not rows: st.info("Nie masz jeszcze zapisanych analiz FMS."); return
    for row in rows:
        aid,exercise,sag,front,payload,status,text,created=row
        with st.expander(f"#{aid} · {exercise} · {created}"):
            st.write("Plik z boku:",sag); st.write("Plik z przodu:",front)
            st.write("Ocena LLM:", text or "Brak oceny")
            st.download_button("Pobierz JSON", payload, file_name=f"fms_analysis_{aid}.json", mime='application/json', key=f"fms_json_{aid}")
