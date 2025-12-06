import streamlit as st
import pandas as pd
import time
from Bio import Entrez, SeqIO
from io import StringIO, BytesIO
import xml.etree.ElementTree as ET

def app_downloader():
    st.header("🧬 GenBank Sequence Downloader")
    st.info("配列データ(FASTA)と、詳細なメタデータ(Excel)を一括取得します。")

    with st.form("downloader_form"):
        col1, col2 = st.columns([1, 1.5])
        with col1:
            st.subheader("設定")
            email = st.text_input("Email (必須)", placeholder="your_email@example.com", help="NCBIの利用規約により必須です")
            target_gene = st.text_input("ターゲット遺伝子", value="COI", help="例: COI, 16S, NADH dehydrogenase subunit 1")
            max_ret = st.number_input("1種あたりの最大取得数", 1, 100, 1)

        with col2:
            st.subheader("リストアップロード")
            uploaded_file = st.file_uploader("種名リスト (CSV/TXT, ヘッダーなし)", type=["csv", "txt"])
        
        submitted = st.form_submit_button("🚀 ダウンロード開始", type="primary", use_container_width=True)

    if submitted:
        if not email:
            st.error("⚠️ Emailアドレスは必須です。")
        elif not uploaded_file:
            st.error("⚠️ 種名リストファイルをアップロードしてください。")
        else:
            try:
                df_input = pd.read_csv(uploaded_file, header=None)
                species_list = df_input[0].tolist()
                Entrez.email = email
                
                fasta_records = []
                metadata_list = []
                
                log_data = [] # For structured logging
                
                status_container = st.status("Searching NCBI Databases...", expanded=True)
                
                for i, sp in enumerate(species_list):
                    status_container.write(f"Searching: **{sp}**... ({i+1}/{len(species_list)})")
                    
                    # 検索
                    term = f'"{sp}"[Organism] AND {target_gene}[All Fields]'
                    try:
                        # 1. ID検索
                        handle = Entrez.esearch(db="nucleotide", term=term, retmax=max_ret)
                        record = Entrez.read(handle)
                        id_list = record["IdList"]
                        
                        if not id_list:
                            log_data.append({"Species": sp, "Status": "❌ Not Found", "Count": 0, "Note": "No ID found"})
                            continue
                        
                        # 2. メタデータ取得 (GB形式XML)
                        handle_gb = Entrez.efetch(db="nucleotide", id=id_list, rettype="gb", retmode="xml")
                        gb_records = Entrez.parse(handle_gb)
                        
                        count = 0
                        for rec in gb_records:
                            # 基本情報
                            accession = rec.get("GBSeq_primary-accession", "")
                            definition = rec.get("GBSeq_definition", "")
                            length = rec.get("GBSeq_length", "")
                            sequence = rec.get("GBSeq_sequence", "").upper()
                            create_date = rec.get("GBSeq_create-date", "")
                            update_date = rec.get("GBSeq_update-date", "")
                            
                            # 論文情報 (最初のReference)
                            refs = rec.get("GBSeq_references", [])
                            journal = ""
                            authors = ""
                            title = ""
                            if refs:
                                first_ref = refs[0]
                                journal = first_ref.get("GBReference_journal", "")
                                title = first_ref.get("GBReference_title", "")
                                auth_list = first_ref.get("GBReference_authors", [])
                                authors = ", ".join(auth_list) if auth_list else ""

                            # 特徴テーブル (Sourceから採取地情報を探す)
                            country = ""
                            lat_lon = ""
                            collection_date = ""
                            collector = ""
                            
                            features = rec.get("GBSeq_feature-table", [])
                            for feat in features:
                                if feat["GBFeature_key"] == "source":
                                    quals = feat.get("GBFeature_quals", [])
                                    for q in quals:
                                        if q["GBQualifier_name"] == "country": country = q["GBQualifier_value"]
                                        if q["GBQualifier_name"] == "lat_lon": lat_lon = q["GBQualifier_value"]
                                        if q["GBQualifier_name"] == "collection_date": collection_date = q["GBQualifier_value"]
                                        if q["GBQualifier_name"] == "collected_by": collector = q["GBQualifier_value"]

                            # FASTA用レコード作成
                            clean_sp = sp.replace(" ", "_")
                            seq_id = f"{clean_sp}_{accession}"
                            fasta_records.append(f">{seq_id} {definition}\n{sequence}\n")
                            
                            # メタデータリスト追加
                            metadata_list.append({
                                "Species": sp,
                                "Accession": accession,
                                "Definition": definition,
                                "Length": length,
                                "Country": country,
                                "Lat_Lon": lat_lon,
                                "Collection_Date": collection_date,
                                "Collector": collector,
                                "Authors": authors,
                                "Journal": journal,
                                "Title": title,
                                "Create_Date": create_date,
                                "Update_Date": update_date
                            })
                            count += 1
                            
                        log_data.append({"Species": sp, "Status": "✅ Success", "Count": count, "Note": ""})
                        time.sleep(0.5) # API制限回避
                        
                    except Exception as e:
                        log_data.append({"Species": sp, "Status": "⚠️ Error", "Count": 0, "Note": str(e)})
                
                status_container.update(label="Download Process Complete!", state="complete", expanded=False)
                
                # 結果表示
                t_log, t_data = st.tabs(["📊 Processing Log", "📝 Preview Metadata"])
                
                with t_log:
                    if log_data:
                        st.dataframe(pd.DataFrame(log_data), use_container_width=True)
                
                with t_data:
                    if metadata_list:
                         st.dataframe(pd.DataFrame(metadata_list), use_container_width=True)
                    else:
                        st.info("No metadata retrieved.")
                
                if fasta_records:
                    st.success(f"Total **{len(fasta_records)}** sequences retrieved.")
                    c_d1, c_d2 = st.columns(2)
                    
                    # FASTAダウンロード
                    fasta_str = "".join(fasta_records)
                    c_d1.download_button("📥 Download FASTA", fasta_str, "sequences.fasta", type="primary", use_container_width=True)
                    
                    # Excelダウンロード
                    if metadata_list:
                        df_meta = pd.DataFrame(metadata_list)
                        excel_buffer = BytesIO()
                        with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
                            df_meta.to_excel(writer, index=False, sheet_name='Metadata')
                        
                        c_d2.download_button(
                            "📥 Download Metadata (Excel)",
                            excel_buffer.getvalue(),
                            "metadata.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            use_container_width=True
                        )
                else:
                    st.warning("データが見つかりませんでした。")
                    
            except Exception as e:
                st.error(f"エラーが発生しました: {e}")
