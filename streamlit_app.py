import streamlit as st
from iso639 import ALL_LANGUAGES
from paralex import paralex_factory
from paralex.validate import paralex_validation
from pathlib import Path
from tempfile import TemporaryDirectory
import pandas as pd
from types import SimpleNamespace

if 'num_csv' not in st.session_state:
    st.session_state.num_csv = 1
if 'contributors' not in st.session_state:
    st.session_state.contributors = 1

def increment_elt(attr):
    val = getattr(st.session_state, attr)
    setattr(st.session_state, attr, val + 1)


st.write("My first Streamlit app 🎈")

st.header("Enter metadata")

codes = [lg.part3 for lg in ALL_LANGUAGES]

left, right = st.columns([5,1],vertical_alignment="center")
title = left.text_input("Title")
name = right.text_input("Short name")

left, right = st.columns([1,1],vertical_alignment="center")
md = {"title":title,
             "version": left.text_input("Version", value="1.0"),
             "languages_iso639": right.multiselect("ISO 639 codes", codes),
            "files":{},
             "contributors": []
             }
files = {}

files_form_block = st.container(border=True)
all_names = ["forms", "lexemes", "cells", "feature-values",
             "sounds", "graphemes", "tags", "frequency"]
files_form_block.header("Tables")
left, right = files_form_block.columns([4, 1], vertical_alignment="center")
for i in range(st.session_state.num_csv):
    file_upload = left.file_uploader(f"Upload file n°{i+1}", type=["csv"], key=f"file-{i+1}")
    fname = right.selectbox("Which table is this ?", all_names, key=f"table-{i+1}")

    if file_upload:
        files[fname] = file_upload # something to do here !
        md["files"][fname] = {"path": file_upload.name}
        files_form_block.write("Uploaded ! ")
files_form_block.button("Add a csv file", on_click=increment_elt, args=("num_csv",), type="primary")

auth_form_block = st.container(border=True)
auth_form_block.header("Contributors")
left, right = auth_form_block.columns([4, 2], vertical_alignment="center")
for i in range(st.session_state.contributors):
    title_text = "First and last name"
    title = left.text_input(title_text,placeholder=title_text,label_visibility="collapsed", key=f"title-{i+1}")
    orcid_text = "ORCID"
    orcid = right.text_input(orcid_text, placeholder=orcid_text,label_visibility="collapsed", key=f"orcid-{i+1}")
    md["contributors"].append({"title": title, "orcid": orcid})
auth_form_block.button("Add a contributor", on_click=increment_elt, args=("contributors",), type="primary")

st.divider()

package_name = f"{name}.package.json"

with TemporaryDirectory() as tmpdir:
    if file_upload:
        for fname in files:
            contents = files[fname]
            tmpfile = Path(tmpdir) / contents.name
            with open(tmpfile, "wb") as f:
                f.write(contents.read())
        package = paralex_factory(**md, basepath=tmpdir)


        st.header("Frictionless validation")
        res = package.validate()
        # Table with tasks
        errs = pd.DataFrame(res.flatten())

        st.write(errs)

        json_package = package.to_json()

        st.header("Paralex validation")

        tmppckg = Path(tmpdir) / package_name
        with open(tmppckg, "w") as f:
            f.write(json_package)

        args = SimpleNamespace(basepath=Path(tmpdir),
                               package=tmppckg,
                               )
        res = paralex_validation(args)
        st.write(res)
        st.download_button("Download the json package", json_package, package_name, "json")



# Done:
# 1: Load data files
# 2: Enter some metadata

# To do:
# 3: Generate yaml and json file
# 4: Frictionless validation
# 5: Paralex validation
