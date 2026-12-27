"""Build the detailed JCR-Q1-style English manuscript as a submission-ready DOCX."""

from __future__ import annotations

from collections import OrderedDict
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs"
FIG = OUT / "manuscript_figures"
EXT = OUT / "manuscript_figures_extended"
DOCX = OUT / "Mapping_aware_inner_ear_foundation_models_JCR1_manuscript_v2.docx"

NAVY = "173E4D"
TEAL = "2D6E7E"
GREY = "5F6B73"


def set_font(run, name="Times New Roman", size=11, bold=None, italic=None, color=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        later = {
            "noWrap", "tcMar", "textDirection", "tcFitText", "vAlign",
            "hideMark", "headers", "cellIns", "cellDel", "cellMerge",
            "tcPrChange",
        }
        anchor = next(
            (node for node in tc_pr if node.tag.rsplit("}", 1)[-1] in later),
            None,
        )
        if anchor is None:
            tc_pr.append(shd)
        else:
            anchor.addprevious(shd)
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=100, bottom=80, end=100):
    tc_pr = cell._tc.get_or_add_tcPr()
    mar = tc_pr.first_child_found_in("w:tcMar")
    if mar is None:
        mar = OxmlElement("w:tcMar")
        later = {
            "textDirection", "tcFitText", "vAlign", "hideMark", "headers",
            "cellIns", "cellDel", "cellMerge", "tcPrChange",
        }
        anchor = next(
            (node for node in tc_pr if node.tag.rsplit("}", 1)[-1] in later),
            None,
        )
        if anchor is None:
            tc_pr.append(mar)
        else:
            anchor.addprevious(mar)
    for side, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = mar.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    node = OxmlElement("w:tblHeader")
    node.set(qn("w:val"), "true")
    tr_pr.append(node)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("Page ")
    set_font(run, size=9, color=GREY)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    paragraph._p.append(fld)
    run = paragraph.add_run(" of ")
    set_font(run, size=9, color=GREY)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "NUMPAGES")
    paragraph._p.append(fld)


def add_line_numbering(section):
    sect_pr = section._sectPr
    node = sect_pr.find(qn("w:lnNumType"))
    if node is None:
        node = OxmlElement("w:lnNumType")
        later = {
            "pgNumType", "cols", "formProt", "vAlign", "noEndnote",
            "titlePg", "textDirection", "bidi", "rtlGutter", "docGrid",
            "printerSettings", "sectPrChange",
        }
        anchor = next(
            (child for child in sect_pr if child.tag.rsplit("}", 1)[-1] in later),
            None,
        )
        if anchor is None:
            sect_pr.append(node)
        else:
            anchor.addprevious(node)
    node.set(qn("w:countBy"), "1")
    node.set(qn("w:restart"), "continuous")
    node.set(qn("w:distance"), "360")


def configure(doc):
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)
    section.header_distance = Cm(0.8)
    section.footer_distance = Cm(0.8)
    add_line_numbering(section)
    header = section.header.paragraphs[0]
    header.text = "MAPPING-AWARE REPRESENTABILITY IN INNER-EAR FOUNDATION MODELS"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for r in header.runs:
        set_font(r, size=8, color=GREY)
    add_page_number(section.footer.paragraphs[0])

    normal = doc.styles["Normal"]
    set_font(normal, size=11)
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.first_line_indent = Cm(0.74)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for level, size, color in [(1, 14, NAVY), (2, 12, TEAL), (3, 11.5, NAVY)]:
        st = doc.styles[f"Heading {level}"]
        set_font(st, size=size, bold=True, color=color)
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.space_before = Pt(12 if level == 1 else 9)
        st.paragraph_format.space_after = Pt(4)
        st.paragraph_format.first_line_indent = None

    title = doc.styles["Title"]
    set_font(title, size=18, bold=True, color=NAVY)
    title.paragraph_format.space_after = Pt(10)
    title.paragraph_format.keep_with_next = True
    return section


def para(doc, text="", *, bold_lead=None, italic=False, size=11, align=None, indent=True):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    if not indent:
        p.paragraph_format.first_line_indent = None
    if bold_lead and text.startswith(bold_lead):
        r = p.add_run(bold_lead)
        set_font(r, size=size, bold=True)
        text = text[len(bold_lead):]
    r = p.add_run(text)
    set_font(r, size=size, italic=italic)
    return p


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.first_line_indent = None
    p.paragraph_format.left_indent = Cm(0.65)
    r = p.add_run(text)
    set_font(r, size=10.5)
    return p


def equation_text(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = None
    r = p.add_run(text)
    set_font(r, name="Cambria Math", size=11)
    return p


def page_break(doc):
    doc.add_page_break()


def add_table(doc, caption, headers, rows, widths=None, font_size=9):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = None
    p.paragraph_format.keep_with_next = True
    r = p.add_run(caption)
    set_font(r, size=10, bold=True, color=NAVY)
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = True
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        if widths:
            c.width = Cm(widths[i])
        set_cell_shading(c, "DCEBEE")
        set_cell_margins(c)
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        c.text = ""
        run = c.paragraphs[0].add_run(h)
        set_font(run, size=font_size, bold=True)
        c.paragraphs[0].paragraph_format.first_line_indent = None
    for ridx, row in enumerate(rows):
        cells = table.add_row().cells
        for i, value in enumerate(row):
            if widths:
                cells[i].width = Cm(widths[i])
            set_cell_margins(cells[i])
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            if ridx % 2:
                set_cell_shading(cells[i], "F5F8F9")
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(value))
            set_font(run, size=font_size)
            cells[i].paragraphs[0].paragraph_format.first_line_indent = None
            cells[i].paragraphs[0].paragraph_format.line_spacing = 1.05
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_figure(doc, image_path, caption, width_cm=16.4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = None
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(image_path), width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.paragraph_format.first_line_indent = None
    cap.paragraph_format.space_after = Pt(8)
    cap.paragraph_format.line_spacing = 1.15
    r = cap.add_run(caption)
    set_font(r, size=9)
    return cap


def add_reference(doc, number, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.55)
    p.paragraph_format.first_line_indent = Cm(-0.55)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(f"{number}. ")
    set_font(r, size=9.5)
    r = p.add_run(text)
    set_font(r, size=9.5)


def build():
    doc = Document()
    configure(doc)
    doc.core_properties.title = "Mapping-aware representability and label-transfer benchmarking of single-cell foundation models in the inner ear"
    doc.core_properties.subject = "JCR Q1 methods and bioinformatics initial manuscript"
    doc.core_properties.author = "[Authors to be supplied]"
    doc.core_properties.keywords = "single-cell RNA sequencing; foundation model; inner ear; orthology; label transfer; Geneformer; scGPT"

    # Title page
    p = doc.add_paragraph(style="Title")
    p.paragraph_format.first_line_indent = None
    p.add_run(
        "Mapping-aware representability and label-transfer benchmarking of "
        "single-cell foundation models in the inner ear"
    )
    para(doc, "Running title: Mapping-aware inner-ear foundation-model benchmark", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
    para(doc, "Article type: Methods / Bioinformatics benchmark", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
    para(doc, "[Author names, affiliations, ORCID identifiers and corresponding-author details to be supplied before submission]", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
    page_break(doc)

    doc.add_heading("Abstract", level=1)
    abstract = (
        "Single-cell foundation models are increasingly proposed for cell-type annotation, yet their inputs are "
        "constructed from human identifiers, species-specific gene mappings and fixed or finite token contexts. "
        "For cross-species applications such as the mouse and human inner ear, it remains unclear how much "
        "information is lost before a pretrained transformer receives expression, whether a global vocabulary "
        "coverage statistic predicts annotation performance, and how supervised adaptation changes that boundary. "
        "We developed a mapping-aware audit and label-transfer benchmark for Geneformer-V2-104M and the whole-human "
        "scGPT model. Across 20,135 detected mouse cochlear genes, 5.30% of identifiers were unresolved, 20.69% had "
        "no human orthologue and 74.00% had a single human orthologue under the NCBI resource; only 0.22–1.35% of "
        "single-mapped genes fell outside four model vocabularies. The strict single-orthologue policy of HCOP changed "
        "absolute expression-weighted visibility relative to NCBI from approximately 90–91% to 63–64%, and the same "
        "mapping-resource effect replicated across 30,634 developing mouse cochlear cells. In author-labelled human "
        "vestibular epithelium, fixed embeddings achieved balanced accuracies of 88.8% (Geneformer) and 83.4% (scGPT) "
        "under random five-fold evaluation and 86.0% and 79.6% when entire samples were held out. However, "
        "PCA/HVG plus balanced logistic regression reached 94.6% and 92.8%, and a long-budget semi-supervised scANVI "
        "baseline reached 94.6% and 92.2%, respectively. Paired contrasts therefore did not support a general advantage "
        "of frozen foundation-model embeddings over strong expression-space baselines. Under fixed weights, cells "
        "and splits, changing only mapping or tokenized input changed performance in a model- and readout-specific "
        "way, with greater scGPT KNN sensitivity but no monotonic rule based on coverage. Transfer between "
        "human tissue and organoid domains was strongly directional. Native-context full-parameter training, rather "
        "than short-context extrapolation, yielded balanced accuracies of 92.16% for Geneformer across five seeds with 4,096-token "
        "context and 86.79% for scGPT with 1,200-token context. Paired comparisons showed a stable gain from full "
        "parameter adaptation of +4.59 percentage points for scGPT and a more variable mean gain of +1.09 for "
        "Geneformer. In a matched miniature three-arm pretraining ablation, real inner-ear co-expression compressed "
        "the learned representational geometry and improved selected supervised-adaptation contrasts relative to a "
        "shuffled corpus, but frozen-transfer gains were small and architecture-dependent. A global invisible-expression "
        "fraction was not a calibrated predictor of individual prediction errors, and strict single-orthologue mapping "
        "preferentially depleted maturation, developmental-transcription-factor and synapse/ion-channel modules even "
        "though global hair-cell loss was modest. In an independent author-labelled adult human utricle cohort, "
        "frozen Geneformer reached 81.8% balanced accuracy versus 80.6% for an HVG-logistic baseline, while treated "
        "cells exposed a severe domain boundary. These findings position the output "
        "as a reproducible mapping audit and label-transfer benchmark, rather than a universal usable/unusable "
        "threshold card."
    )
    para(doc, abstract, indent=False)
    para(doc, "Keywords: single-cell RNA sequencing; foundation models; Geneformer; scGPT; orthology; inner ear; label transfer; benchmarking", indent=False)

    doc.add_heading("Significance", level=1)
    para(
        doc,
        "This study shows that the practical boundary of a single-cell foundation model begins before tokenization: "
        "the selected identifier and orthology resource determines the global expression-visible set, while residual "
        "vocabulary exclusion after a unique mapping is comparatively small. The benchmark further separates "
        "representability, frozen-embedding label transfer, supervised head training and native-context full-model "
        "adaptation, and adds a matched miniature pretraining ablation showing that structured expression "
        "co-variation changes representation without guaranteeing universal transfer gains. It provides reusable "
        "data, figures, source tables and reporting rules for inner-ear studies "
        "without converting uncalibrated cell-level visibility fractions into universal thresholds.",
    )
    page_break(doc)

    doc.add_heading("1. Introduction", level=1)
    para(
        doc,
        "The inner ear is a compact sensory organ whose function depends on a heterogeneous set of hair cells, "
        "supporting cells, neurons, mesenchymal cells and transient developmental populations [1–4]. Single-cell "
        "RNA sequencing (scRNA-seq) and single-nucleus RNA sequencing (snRNA-seq) have resolved much of this "
        "heterogeneity, but human cochlear and vestibular tissues remain difficult to obtain, particularly across "
        "development and disease. Cross-species label transfer and pretrained cell representations therefore have "
        "substantial practical value for inner-ear research [1–6]."
    )
    para(
        doc,
        "Large transformer models such as Geneformer and scGPT learn transferable cell representations from large "
        "corpora [7,8], while earlier pretrained language models established the feasibility of data-driven cell-type "
        "annotation [9]. Their apparent simplicity at inference—an expression vector enters a model and an embedding "
        "or label emerges—conceals a sequence of decisions: mouse symbols must be resolved to gene identifiers, "
        "cross-species orthologues must be selected, ambiguous mappings must be accepted or rejected, identifiers must "
        "belong to the model vocabulary, expression values must be transformed or binned, and detected genes must be "
        "ordered and truncated or sampled to fit the model context. Integration benchmarks have shown that preprocessing, "
        "feature selection, batch structure and evaluation design materially affect single-cell conclusions [5,6,10–12], "
        "but these stages have often been compressed into one opaque notion of vocabulary coverage."
    )
    para(
        doc,
        "A narrow framing—'wide vocabulary versus narrow vocabulary'—is insufficient for two reasons. First, a gene "
        "can fail before vocabulary membership is evaluated because its mouse symbol is unresolved, because no human "
        "orthologue is recorded, or because the orthology resource encodes multiple human candidates. Second, even a "
        "visible gene is represented through model-specific tokenization, pretraining, pooling and sequence construction. "
        "A global fraction of nominally visible genes can therefore describe preprocessing without predicting which "
        "individual cell is correctly classified. This distinction is especially important in the inner ear, where "
        "small rare populations and dramatic developmental state changes make a universal performance threshold "
        "biologically implausible."
    )
    para(
        doc,
        "Here we build a mapping-aware representability audit and supervised label-transfer benchmark for the inner ear. "
        "We audit NCBI Gene, g:Orth and the Human Gene Nomenclature Committee Comparison of Orthology Predictions "
        "(HCOP) resource using Ensembl-supported identifier resources [13,14], reconstruct and qualify cell labels in a 30,634-cell developing mouse cochlear "
        "dataset, evaluate author-labelled human vestibular and tissue–organoid transfer, and perform native-context "
        "full-parameter training for Geneformer-V2-104M (4,096 tokens) and scGPT whole-human (1,200 tokens). The study "
        "asks four connected questions: where information is lost before model input; whether a global vocabulary "
        "fraction explains downstream annotation; whether label count and adaptation depth change performance; and "
        "where domain and label-ontology boundaries limit transportability. The resulting contribution is a reproducible "
        "audit and benchmark with explicit boundary conditions, not a generic usable/unusable decision card."
    )

    doc.add_heading("2. Results", level=1)
    doc.add_heading("2.1 Mapping resources, rather than the residual width of model vocabularies, dominate global representability", level=2)
    para(
        doc,
        "The mouse neonatal hair-cell dataset GSE71982 contained 20,135 genes detected in at least one of 301 "
        "high-confidence cells [2]. Under the prespecified NCBI approach, 1,067 genes (5.30%) had an unresolved mouse "
        "symbol, 4,166 (20.69%) had no recorded human orthologue and 14,902 (74.00%) resolved to a single human "
        "orthologue (Figure 1a). Once this unique mapping was established, only 0.22%, 0.95%, 1.35% and 0.54% of "
        "genes mapped by NCBI fell outside Geneformer-V2-104M, scGPT whole-human, scGPT Census and Geneformer-30M "
        "vocabularies, respectively. Thus, in this dataset, the dominant global exclusion occurred before the comparison "
        "of residual vocabulary width."
    )
    add_figure(
        doc,
        FIG / "figure1_mapping_representability.png",
        "Figure 1. Mapping resources determine global input representability. (a) Decomposition of 20,135 detected "
        "mouse genes under the NCBI identifier and orthologue workflow into unresolved mouse symbols, no human "
        "orthologue, single orthologue outside each vocabulary and single orthologue visible to the model. "
        "(b) Expression-weighted visibility in neonatal hair cells and non-hair cells; values are the proportion of "
        "normalized expression retained after mapping and vocabulary filtering. (c) Detected-gene percentages for "
        "NCBI and HCOP under their respective single, multiple and none/unresolved policies. HCOP strict single-policy "
        "visibility is lower because multi-orthologue candidates are not silently accepted. Source data are provided "
        "for every panel.",
    )
    para(
        doc,
        "The older g:Orth snapshot initially appeared to leave 32.4% of detected genes without a mapping. Decomposition "
        "showed that this aggregate was heterogeneous: it included genes represented by an exact current symbol (2,975), "
        "a unique synonym (2,531), an ambiguous synonym (42) or an unresolved identifier (975), together with NCBI "
        "single-orthologue mappings recoverable by current gene identifiers (1,903) and genes for which NCBI also "
        "recorded no human orthologue (3,603). Protein-coding genes accounted for 3,097 of the 6,523 unmatched genes, "
        "whereas ncRNA, pseudogenes and unresolved gene types contributed to the remainder. The 32.4% value therefore "
        "cannot be interpreted as a protein-coding biological absence."
    )
    para(
        doc,
        "Direct use of the HCOP human–mouse full table exposed sensitivity to the definition of a valid mapping. Among "
        "20,135 detected genes, HCOP recorded no human candidate for 3,780 (18.77%), multiple human candidates for "
        "4,869 (24.18%) and a single candidate for 11,486 (57.05%). Of 10,819 genes classified as single by both NCBI "
        "and HCOP, 10,812 (99.935%) pointed to the same Ensembl identifier. The resources therefore agreed strongly "
        "when both produced a unique answer; their difference in absolute coverage arose mainly from coverage and "
        "multi-orthologue handling (Figure 1c)."
    )
    para(
        doc,
        "Expression weighting further showed that global vocabulary width was not coupled to hair-cell-specific "
        "loss. Under NCBI mapping, retained normalized expression was 91.17% and 90.58% in hair cells for "
        "Geneformer-V2-104M and scGPT whole-human, respectively, versus 91.30% and 91.35% in non-hair cells "
        "(Figure 1b). The absence of a large hair-cell deficit was not consistent with uniform loss of the cell type "
        "most relevant to inner-ear biology."
    )

    doc.add_heading("2.2 Orthologue-policy loss is concentrated in specific functional modules and biotypes", level=2)
    para(
        doc,
        "A global hair-cell versus non-hair-cell comparison can conceal selective loss of biologically important "
        "programmes. We therefore prespecified mechanotransduction, IHC/OHC maturation, synapse/ion-channel, "
        "development/transcription-factor and hereditary-deafness modules, plus a 251-gene PanelApp hearing-loss "
        "panel. Under HCOP strict-single mapping, expression retention ranged from 16.47% for synapse/ion-channel "
        "genes (20 detected genes) and 18.79% for developmental transcription factors (21) to 49.90% for IHC/OHC "
        "maturation (21), 80.95% for mechanotransduction (19), 65.04% for classic hair-cell markers (10) and 68.76% "
        "for the hereditary-deafness panel (47) (Extended Data Figure 2a)."
    )
    para(
        doc,
        "In logistic models adjusted for mean expression and gene length, HCOP strict-single mapping remained "
        "less likely for synapse/ion-channel genes (odds ratio 0.083, 95% CI 0.023–0.297; BH q=0.00076), "
        "development/transcription factors (0.247, 0.103–0.592; q=0.0052) and IHC/OHC maturation (0.292, "
        "0.119–0.717; q=0.0145). Mechanotransduction 0.654, classic hair markers 0.449 and the hereditary-deafness "
        "panel 0.622 did not reach adjusted significance (Extended Data Figure 2b). The mapping policy therefore "
        "does not merely delete lowly expressed genes; it changes which functional programmes enter the model."
    )
    para(
        doc,
        "Allowing a primary HCOP-supported candidate restored mean protein-coding expression retention from "
        "68.32% to 99.59%. By contrast, ncRNA retention changed only from 41.05% to 41.06% and pseudogene retention "
        "from 5.47% to 6.30% (Extended Data Figure 2c). Multi-candidate handling primarily rescues protein-coding "
        "records; it does not resolve most non-coding or pseudogene loss. This module- and biotype-resolved audit "
        "provides biological specificity beyond a single global visibility percentage."
    )
    add_figure(
        doc,
        EXT / "extended_data_2_module_mapping_loss.png",
        "Extended Data Figure 2. Functional-module and biotype-resolved mapping loss. (a) Expression retention under "
        "HCOP strict-single and primary-supported policies for prespecified inner-ear and hereditary-deafness "
        "modules. (b) Odds ratios for strict-single HCOP mapping adjusted for mean expression and log gene length; "
        "horizontal intervals are 95% confidence intervals and q values are Benjamini–Hochberg adjusted across the "
        "six prespecified modules. (c) Expression retention by mouse gene biotype. Module membership was fixed "
        "before policy comparison; source gene lists and model-adjusted coefficients are provided.",
    )

    doc.add_heading("2.3 Fixed-weight input interventions reveal model-specific sensitivity without a monotonic coverage rule", level=2)
    para(
        doc,
        "Associations between mapping resources and global visibility do not establish that changing the model's "
        "observed input changes downstream behaviour. We therefore held weights, cells, labels and partitions fixed "
        "on the 301-cell Hair/non-hair task and changed only the mapping resource, sequence membership or matched "
        "negative-control subset over ten paired repeated stratified five-fold evaluations. Under balanced logistic "
        "classification, Geneformer reached 99.34% with NCBI single mapping; g:Orth, HCOP strict, HCOP "
        "primary-supported, matched expression/length/biotype deletion, token-matched deletion, protein-only and "
        "hair-marker-ablated inputs differed by −0.02, −0.59, −0.48, −0.41, −0.41, 0.00 and −0.18 percentage points. "
        "scGPT reached 97.17% with NCBI and changed by +1.06, +1.20, −0.18, +1.16, +1.16, −0.46 and +0.06 points, "
        "respectively (Figure 2a,b)."
    )
    para(
        doc,
        "The more local cosine-KNN readout showed stronger scGPT input sensitivity: HCOP strict mapping lowered "
        "balanced accuracy by 1.43 points, protein-only input by 2.18 and hair-marker ablation by 1.64, whereas "
        "expression/length-matched deletion and token-matched deletion each increased it by 0.95 points. Geneformer "
        "KNN was less sensitive and even increased by 1.28 points under strict HCOP (Figure 2c). Because this task was "
        "near its performance ceiling, the absolute logistic differences were small. More importantly, removing or "
        "restricting genes did not monotonically reduce accuracy: sequence order, normalization and the readout "
        "interacted with the audited input. These contrasts are causal for the observed model input under fixed "
        "weights, but they are not matched pretraining or architecture ablations."
    )
    add_figure(
        doc,
        FIG / "figure6_controlled_input_interventions.png",
        "Figure 2. Fixed-weight input-layer interventions. (a) Balanced accuracy for Geneformer and scGPT under "
        "balanced logistic and cosine-KNN readouts while weights, 301 cells, binary labels and paired partitions "
        "remain fixed. NCBI single is the reference; g:Orth, strict/primary-supported HCOP, expression-length-"
        "biotype matched deletion, token-count-matched deletion, protein-coding-only and hair-marker-ablated "
        "inputs form paired interventions. (b,c) Paired differences from the same NCBI input over ten repeated "
        "stratified five-fold seeds; points are seed means and error bars are one seed SD. Negative values indicate "
        "worse input-layer sensitivity for the balanced logistic and KNN readouts separately.",
    )

    doc.add_heading("2.4 The mapping-resource effect replicates across developing mouse cochlea", level=2)
    para(
        doc,
        "To test whether the mapping effect was a property of the small neonatal dataset, we converted all four "
        "GSE137299 matrices into cell-by-gene sparse matrices: 5,253 E14, 7,961 E16, 14,043 P1 and 3,377 P7 cells, "
        "for 30,634 cells and 24,898 union gene rows [2]. The original study did not distribute final per-cell author "
        "labels in these GEO files, so we reconstructed high-confidence labels from published and experimentally "
        "validated cochlear markers. A cell was assigned only when its leading panel exceeded the next panel by at "
        "least 0.20 and at least two primary marker genes were detected; otherwise it remained low-confidence. "
        "A total of 12,406 cells (40.50%) received coarse labels, comprising hair cells, prosensory/supporting cells, "
        "Kölliker-organ cells and roof cells; the remaining 59.50% were not forced into categories (Figure 2a)."
    )
    add_figure(
        doc,
        FIG / "figure2_gse137299_scale.png",
        "Extended Data Figure 4. Scale and developmental-stage replication of mapping sensitivity. (a) Cell counts by developmental "
        "stage after marker-panel reannotation; low-confidence cells are retained as unassigned. (b) NCBI and HCOP "
        "expression-weighted visibility for Geneformer-V2-104M and scGPT whole-human across E14, E16, P1 and P7. "
        "(c) Internal AUROC of mature hair-cell markers withheld from the primary annotation panels. Low early-stage "
        "values diagnose immature marker state and bound the use of these marker labels as a gold-standard performance "
        "set. Source data are provided.",
    )
    para(
        doc,
        "As an external sanity check, the reconstructed P1 count was 1,055 hair cells, close to the approximately "
        "1,047 hair cells reported in the source study [2]. Withheld mature hair-cell markers showed AUROC 0.907 at "
        "P1 and 0.994 at P7, but only 0.510 at E14 and 0.592 at E16 (Figure 2c). This stage dependence reveals label "
        "maturity rather than a performance property of the foundation model. Accordingly, GSE137299 was reserved for "
        "scale and stage audits and was not substituted for author-labelled human performance data."
    )
    para(
        doc,
        "Across all stages, NCBI mapping retained 91.33–94.12% of expression for Geneformer and 90.82–93.49% for "
        "scGPT. Under the strict single-HCOP policy, the corresponding ranges were 66.44–68.54% and 65.86–68.01% "
        "(Figure 2b). The effect of mapping resource was therefore much larger than the difference between the two "
        "human vocabularies, and it persisted across independent cells, developmental times and reconstructed cell "
        "groups."
    )

    doc.add_heading("2.5 Fixed human embeddings show high within-domain transfer but asymmetric cross-domain transfer", level=2)
    para(
        doc,
        "We next asked how fixed foundation-model representations perform when labels are author-provided. For the "
        "human utricular sensory epithelium, labels were available for five sensory epithelial cell groups across "
        "8 samples; after stratification by cell type and condition with at most 200 cells per stratum, 1,677 cells "
        "were analyzed. A balanced logistic classifier on frozen Geneformer embeddings reached 88.82% balanced "
        "accuracy under random five-fold cross-validation and 86.03% under leave-one-sample-out evaluation. scGPT "
        "achieved 83.39% and 79.57%, respectively (Figure 3a). The decrease after holding out whole samples showed "
        "that cell-level random splitting was optimistic, although both models retained substantial sample-transfer "
        "signal."
    )
    para(
        doc,
        "Conditional transfer was less stable. Training and testing across the two indicated conditions produced "
        "74.79% (Geneformer) and 68.93% (scGPT) balanced accuracy in the od→vs direction, but 68.06% and 50.58% in "
        "the reverse direction. The lower reverse score for scGPT approached the three-class region of the metric "
        "despite balanced evaluation, indicating a directional interaction between the label distribution, cell state "
        "and embedding space rather than a model-global constant."
    )
    para(
        doc,
        "In the shared six-class human tissue–organoid comparison, within-domain performance remained high. A tissue "
        "leave-sample evaluation reached 88.85% balanced accuracy for Geneformer and 86.43% for scGPT; organoid "
        "leave-sample evaluation reached 96.26% and 95.92%, respectively. Directed transfer reduced performance to "
        "66.88% for Geneformer and 61.52% for scGPT from tissue to organoid (Figure 3b). In the reverse direction, "
        "balanced accuracy was 80.93% and 74.43%. Hair cells showed partial class-specific retention: F1 was 0.866 "
        "for Geneformer and 0.654 for scGPT in tissue→organoid transfer, increasing to 0.953 and 0.846 in the reverse "
        "direction (Figure 3c). These results defined a domain-direction boundary, not a uniformly failing or uniformly "
        "transferable hair-cell representation."
    )
    add_figure(
        doc,
        FIG / "figure3_human_transfer.png",
        "Extended Data Figure 5. Human tissue-organoid label transfer is directionally asymmetric. (a) Balanced accuracy of balanced logistic "
        "classifiers on frozen embeddings from human utricular sensory epithelium under random five-fold, "
        "leave-one-sample-out and two conditional-transfer schemes (od→vs and vs→od). Cells are prediction units; "
        "leave-one-sample evaluation respects the sample hierarchy. (b) Human tissue–organoid within-domain "
        "leave-sample and directed cross-domain balanced accuracy for the six shared classes. LS, leave-sample; "
        "T→O, tissue→organoid; O→T, organoid→tissue. (c) Hair-cell F1 in the two directed cross-domain tasks. "
        "Source data are provided.",
    )

    doc.add_heading("2.6 Strong conventional baselines bound the incremental value of frozen foundation-model embeddings", level=2)
    para(
        doc,
        "We next evaluated whether frozen foundation-model embeddings added information beyond standard "
        "expression-space baselines on exactly the same 1,677 cells, five-class labels and partitions. PCA/HVG plus "
        "balanced logistic regression achieved 94.56% balanced accuracy under random five-fold evaluation and 92.75% "
        "under leave-one-sample-out evaluation. Without PCA, HVG plus balanced logistic regression reached 93.92% and "
        "93.26%; HVG KNN reached 86.91% and 82.65%; and a training-fold marker-score nearest-centroid classifier "
        "reached 82.22% and 74.76%. The corresponding frozen Geneformer and scGPT values were 88.82/86.03% and "
        "83.39/79.57% (Extended Data Figure 1a,b)."
    )
    para(
        doc,
        "A long-budget scANVI reference-mapping baseline, run with two layers, latent dimension 30 and up to "
        "150 SCVI-initialization plus 100 scANVI epochs, reached 94.60% under random five-fold evaluation, 92.15% "
        "under leave-one-sample-out evaluation and 87.79% across the two condition directions (Extended Data Figure 1). "
        "Thus, semi-supervised reference mapping was competitive with the strongest linear expression-space baseline "
        "and outperformed both frozen foundation-model embeddings. Target expression was used without target labels "
        "during SCVI/scANVI training, so this is a legitimate reference-mapping comparator rather than a classifier "
        "trained on test labels."
    )
    para(
        doc,
        "Paired cell-level bootstrap with sample-cluster resampling quantified the distinctions. Relative to "
        "HVG-logistic, Geneformer was lower by 5.10 percentage points under random evaluation (95% CI 3.58–6.59; BH "
        "q<0.001) and 7.23 points under leave-one-sample evaluation (4.88–9.13; q<0.001); scGPT was lower by 10.53 and "
        "13.69 points. scANVI configuration B exceeded Geneformer by 5.78 points under random evaluation (4.13–7.38), "
        "6.12 points under leave-one-sample evaluation (3.84–11.27), and 14.34 and 20.23 points in the two condition "
        "directions. In contrast, scANVI minus HVG-logistic crossed zero in every scheme (+0.68, −1.11, −1.57 and "
        "−0.31 points; all BH q>0.31). With eight biological samples, exact paired sign-flip tests gave the same "
        "qualification: scANVI exceeded Geneformer under random evaluation (p=0.0078, q=0.039) but not HVG-logistic "
        "(p=0.469); sample-level p values therefore provide low-resolution robustness evidence rather than a substitute "
        "for the cell-conditioned paired intervals."
    )
    para(
        doc,
        "To exclude processed-matrix artefacts, we reconstructed the exact 1,677 analysis cells from the eight "
        "original deposited GSE207817 10x UMI matrices. Raw-UMI balanced accuracies under random and leave-sample "
        "evaluation were 94.30/93.31% for training-fold HVG-logistic, 89.09/87.21% for Geneformer, 82.01/77.66% "
        "for scGPT and 94.46/91.89% for long-budget scANVI. Raw scANVI condition-direction evaluation was 86.53%. "
        "The raw-count reanalysis therefore preserves the central ordering and strong conventional-baseline "
        "qualification, showing that the benchmark conclusion is not created by gEAR processing."
    )
    para(
        doc,
        "The corresponding Luca raw-UMI external sensitivity used the 5,291 uniquely barcode-matched cells. "
        "Source-trained balanced accuracy was 76.59% for HVG-logistic, 75.09% for Geneformer, 79.13% for scGPT "
        "and 80.01% for scANVI with target cells entered only as Unknown. Raw scANVI reached 99.31%, 80.91% "
        "and 73.96% in Time0, Control and Treated cells. Absolute scores and the ranking among Geneformer, scGPT "
        "and scANVI differed from the processed-matrix view, whereas the large independent-domain transfer gap "
        "persisted. This motivates reporting processed and raw-count analyses side by side."
    )
    add_figure(
        doc,
        EXT / "extended_data_1_conventional_baselines.png",
        "Extended Data Figure 1. Strong conventional baselines and paired performance contrasts. (a) Balanced "
        "accuracy under random five-fold and leave-one-sample evaluation for frozen Geneformer/scGPT embeddings, "
        "PCA/HVG logistic regression, HVG logistic regression, HVG-KNN, training-fold marker-score classification "
        "and long-budget scANVI configuration B. (b) Directed od→vs and vs→od condition transfer. (c) Paired "
        "Geneformer minus HVG-logistic contrasts with 95% cell-stratified or sample-cluster bootstrap intervals "
        "from 2,000 resamples; all methods share cells and partitions. scANVI results are shown separately in the "
        "formal scANVI-versus-comparator paired-bootstrap source table. Cells are prediction units and samples are "
        "biological units.",
    )

    doc.add_heading("2.7 Supervised label count and native-context full adaptation are distinct effects", level=2)
    para(
        doc,
        "WP4 separated three adaptation regimes. First, on native-context frozen embeddings from the 1,677-cell human "
        "utricular dataset, balanced logistic heads were trained with 5, 10, 20, 50, 100, 200 or all available "
        "training labels per class over 20 stratified 70/30 splits. Geneformer balanced accuracy increased from 64.82% "
        "to 91.18%; scGPT increased from 61.25% to 82.83% (Figure 4a). This curve establishes a strong target-label "
        "quantity effect at the classification-head stage. It does not measure zero-shot performance and does not "
        "update the pretrained encoder."
    )
    add_figure(
        doc,
        FIG / "figure4_native_adaptation.png",
        "Figure 4. Native-context supervised adaptation. (a) Frozen-embedding classification-head label-budget curves "
        "from 20 stratified splits; points and error bars are mean ± s.d. of balanced accuracy. Native input ceilings "
        "were 4,096 tokens for Geneformer-V2-104M and 1,200 tokens for scGPT whole-human. (b) Paired difference between "
        "full-parameter adaptation and a frozen-embedding head on the same fresh outer splits for each model "
        "(GF200–204 and sc100–104 complete); values are percentage points. (c) Direct balanced accuracy of native-context "
        "full-parameter training: bars show mean ± s.d. and points show the three computational seeds. Source data "
        "are provided.",
    )
    para(
        doc,
        "Second, we trained the full Geneformer and scGPT encoders plus classification heads with their native "
        "context ceilings rather than a short-context proxy. Geneformer used up to 4,096 tokens and achieved mean "
        "balanced accuracy 92.16% (s.d. 3.64%; range 85.77–94.31%) across five fresh outer splits. scGPT used up to "
        "1,200 tokens and achieved 86.79% across five complete seeds (s.d. 2.00%; range 84.16–88.96%) (Figure 4c; Table 2). These values are direct "
        "results for the specified weights, input construction, learning rates, three-epoch training and sample size. "
        "They are not extrapolations from earlier short-context experiments."
    )
    para(
        doc,
        "Third, comparing full adaptation with the frozen head on exactly the same outer splits showed that the "
        "adaptation-depth effect was model-dependent. scGPT improved in all five splits, with mean paired gain 4.59 "
        "percentage points (range 2.93–7.11). Geneformer changed by +1.09 points on average across five seeds (range −4.22 to +3.14), "
        "with four positive and one negative paired contrast (Figure 4b). Thus, native full-parameter adaptation released additional "
        "information for scGPT in this task, whereas Geneformer's frozen native representation was already sufficiently "
        "expressive that full updates did not provide a reliable mean benefit."
    )

    doc.add_heading("2.8 A global invisible-expression fraction is not a calibrated cell-level predictor", level=2)
    para(
        doc,
        "The preceding mappings create an intuitive risk hypothesis: a cell with more invisible expression should be "
        "more frequently misclassified. We tested this exploratory association across datasets and evaluation schemes. "
        "In the 301-cell mouse dataset, empirical cumulative distributions of invisible-expression fraction for correct "
        "and incorrect predictions nearly overlapped for both models (Figure 5a,b). The Spearman correlations between "
        "invisible fraction and correctness were ρ = −0.028 for Geneformer and ρ = +0.107 for scGPT with balanced "
        "logistic classifiers, neither providing a useful calibrated threshold."
    )
    add_figure(
        doc,
        FIG / "figure5_representability_prediction.png",
        "Figure 5. A global representability fraction does not provide a calibrated cell-level error predictor. "
        "(a,b) Empirical cumulative distributions of invisible normalized-expression fraction in 301 mouse cells, "
        "stratified by correct versus incorrect out-of-fold predictions for Geneformer-V2-104M and scGPT whole-human. "
        "(c) Spearman rank correlation between invisible-expression fraction and prediction correctness for balanced "
        "logistic models in the mouse dataset, human utricle random-cell and leave-sample evaluations, and directed "
        "human tissue–organoid transfer. GF, Geneformer; scGPT, whole-human scGPT. The display does not assign "
        "significance stars because the analyses are exploratory and cells are not independent biological replicates.",
    )
    para(
        doc,
        "The direction did not stabilize after extending the analysis to human data. Across the prespecified balanced "
        "logistic tasks, correlations ranged from negative to modest positive: random-cell utricle ρ = 0.003 for "
        "Geneformer and 0.072 for scGPT; leave-one-sample ρ = 0.035 and 0.105; tissue→organoid ρ = 0.157 and 0.043; "
        "and organoid→tissue ρ = −0.075 and 0.095 (Figure 5c). Some individual correlations had small nominal p values, "
        "but their signs reversed with domain, model and split type, and their magnitudes were too weak to support a "
        "decision threshold. We therefore retain invisible-expression fraction as a preprocessing and risk-audit "
        "descriptor, not as a universal cell-level confidence score."
    )
    para(
        doc,
        "We then tested whether a richer exploratory risk score could rescue cell-level calibration by combining "
        "prediction margin, entropy, invisible count fraction, sequence-truncation fraction, source-class prior and "
        "distance to the nearest training-sample centroid. In human-utricle leave-one-sample evaluation, the "
        "composite score had lower AUROC than the simple one-minus-maximum-probability score for both Geneformer "
        "(0.810 versus 0.828) and scGPT (0.751 versus 0.766), and substantially worse Brier score and expected "
        "calibration error. During tissue→organoid transfer, the composite score improved Brier score and expected "
        "calibration error but still had lower AUROC than the simple score. No configuration produced calibrated "
        "risk across source-domain, target-domain and leave-sample settings (Extended Data Figure 3). We therefore "
        "do not release either score as a universal usable/unusable or probability threshold."
    )
    add_figure(
        doc,
        EXT / "extended_data_3_risk_calibration.png",
        "Extended Data Figure 3. A composite risk score is not universally calibrated. (a) AUROC for the exploratory "
        "six-feature composite score and the simple one-minus-maximum-probability score. (b) Brier score, where "
        "lower is better. Composite scores combine prediction margin, entropy, invisible count fraction, "
        "sequence-truncation fraction, source-class prior and embedding distance to the nearest training-sample "
        "centroid. Comparisons are shown for Geneformer and scGPT under human leave-one-sample, "
        "tissue→organoid and organoid→tissue evaluation. No universal probability or usable/unusable threshold "
        "was derived.",
    )

    doc.add_heading("2.9 An independent adult utricle cohort validates strong domain boundaries but not a foundation-model advantage", level=2)
    add_figure(
        doc,
        FIG / "transportability_envelope.png",
        "Figure 3. Transportability envelope across laboratories, developmental domains and adaptation regimes. Rows "
        "denote whole-sample evaluation, directed tissue-organoid transfer and directed cross-laboratory transfer; "
        "columns denote classical expression-space models, frozen foundation-model embeddings and semi-supervised "
        "reference mapping. Values are balanced accuracy (%); asterisks mark the best reported method within each "
        "row. Grey n/a cells were not evaluated under the prespecified comparator grid. Rankings change with domain, "
        "direction and readout, rather than following a single foundation-model ordering.",
    )
    para(
        doc,
        "To test transportability beyond the original labelled cohort, we used an independently generated and "
        "author-annotated adult human utricle resource from the Luca/Dabdoub laboratory. The validated merged "
        "object contained 5,447 cells and 14 author cell types, which we mapped without target-label fitting to "
        "511 Hair (Type1-HC or Type2-HC) and 4,936 Supporting cells (SC-1–SC-10, SCLC and ERSC). A classifier "
        "trained only on coarse GSE207817 labels reached external balanced accuracy 80.63% with HVG-logistic, "
        "81.81% with frozen Geneformer embeddings and 80.88% with frozen scGPT embeddings (Figure 3a). Ordinary "
        "accuracy was high for all methods because Supporting cells dominate this independently labelled cohort, "
        "but Hair recall was only 61.45%, 63.80% and 62.04%, respectively. A long-budget scANVI reference-mapping "
        "baseline that used source labels and entered target cells only as Unknown reached 84.21% balanced accuracy "
        "and 69.28% Hair recall, outperforming both frozen foundation models. Thus, the independent cohort did not "
        "show a practically large foundation-model gain."
    )
    para(
        doc,
        "External condition strata revealed the boundary. Balanced accuracy was 98.59–99.31% in Time0 and "
        "78.08–78.52% in Control, but fell to 57.35% for HVG-logistic, 73.53% for Geneformer and 66.18% for scGPT "
        "in Treated cells; the corresponding scANVI value was 84.79% (Figure 3b). To bound sample-specific dependence, we reconciled cell barcodes against "
        "the six deposited raw-count files. Unique barcode membership assigned 5,291 cells to the deposited "
        "time0_2, control_1 and treated_2 sample accessions; 154 cells lacked a unique match and were excluded "
        "from held-sample fitting. In operational leave-one-donor-proxy-out evaluation, the treated sample remained "
        "most difficult: balanced accuracy was 73.33% for HVG-logistic, 49.96% for Geneformer and 58.27% for "
        "scGPT, with Geneformer Hair recall of zero (Figure 3c). We reconciled the public provenance rather "
        "than guessing a donor key: the six official Nature Communications supplementary workbooks were "
        "validated, and the official patient table, transparent peer-review file and GEO/BioSample primary "
        "records jointly identify one patient-derived utricle for each uniquely reconciled accession. The "
        "three analyzed specimens were scUntr-2 (age 46, female, left, Time0), scCtrl-1 (age 50, male, right, "
        "24 h control) and scGent-2 (age 46, female, left, 24 h gentamicin). scCtrl-1 differs directly on age "
        "and sex; the two 46-year-old female specimens are distinct official left-side patient-derived "
        "utricles under different biological conditions, not repeat sampling of one organ. We therefore "
        "report strict leave-one-donor-proxy-out within these three specimens. The public files do not expose "
        "a private medical-record identifier or support linkage beyond these specimens, so this operational "
        "key is not presented as a population donor identifier."
    )
    para(
        doc,
        "The bidirectional contrast was strongly asymmetric. Training on Luca coarse author labels and testing "
        "GSE207817 reached 98.70% balanced accuracy with domain-selected HVG-logistic, 94.30% with scGPT and "
        "89.40% with Geneformer. The reverse direction was therefore much easier than GSE207817→Luca. Within-"
        "condition permutation of external labels 5,000 times produced a null mean of approximately 52.0% for "
        "all forward models, whereas observed values were 80.63–84.21% (minimum permutation p=0.0002). After "
        "equalizing Hair and Supporting counts within each external condition, frozen predictions retained "
        "balanced accuracy 80.53% (HVG-logistic), 81.80% (Geneformer), 80.53% (scGPT) and 84.15% (scANVI). "
        "Positive transfer was therefore not an artefact of the class ratio, while target treatment/sample "
        "composition remained the dominant boundary. A 20,000-replicate paired donor-cluster bootstrap, which "
        "resampled the three biological units rather than cells, gave wide but coherent uncertainty: on the "
        "5,291 uniquely reconciled processed cells, pooled balanced accuracy was 77.74% (95% interval "
        "56.23–98.75) for HVG-logistic, 78.91% (71.85–99.35) for Geneformer, 78.06% (65.60–98.58) for scGPT "
        "and 81.74% (77.10–98.70) for scANVI; raw-UMI values were 76.59%, 75.09%, 79.13% and 80.01%, "
        "respectively. Leave-one-donor-proxy-out donor-macro balanced accuracy was 80.93%, 70.06% and 70.19% "
        "on processed data and 81.61%, 76.99% and 72.71% on raw UMI for HVG-logistic, Geneformer and scGPT. "
        "The breadth of these intervals quantifies, rather than hides, the limited donor count."
    )
    para(
        doc,
        "A second independent laboratory and developmental domain was provided by HIEDRA. We retained the "
        "author-defined fetal vestibular Hair and supporting-cell annotations (545 Hair and 2,147 Supporting "
        "cells across nine fetal ages) while keeping the full 55,940-cell object unchanged. Adult-GSE207817-"
        "trained models reached 95.59% balanced accuracy for HVG-logistic, 95.46% for frozen Geneformer, 88.35% "
        "for scGPT and 94.31% for scANVI. The correct interpretation is model-family heterogeneity without a "
        "foundation-model-wide advantage: HVG-logistic minus Geneformer was only 0.14 points (age-cluster "
        "bootstrap 95% CI −1.70 to +2.66; p=0.944) and Geneformer minus scANVI was 1.15 points (−2.63 to +4.26; "
        "p=0.528). Both exceeded scGPT by approximately 7 points. scANVI had the most stable age-equal-weight "
        "performance (95.50±3.44% versus Geneformer 90.74±15.81%). After balancing Hair and Supporting counts "
        "within each fetal age, HVG-logistic and Geneformer were both 95.66%, scANVI 93.44% and scGPT 88.08%; "
        "within-age label permutations produced null means of 50.6–51.4% and all observed p=0.0002. "
        "Geneformer therefore achieved strong, statistically indistinguishable-from-best external transfer, "
        "while the data do not support universal foundation-model superiority."
    )
    add_figure(
        doc,
        FIG / "figure7_independent_adult_utricle_external.png",
        "Extended Data Figure 6. Independent adult human utricle external validation. (a) Balanced accuracy when classifiers "
        "are trained on GSE207817 coarse labels and evaluated without target-label fitting on 5,447 author-"
        "labelled cells from the Luca/Dabdoub merged object. The scANVI baseline uses source labels only and "
        "treats target expression as Unknown. (b) External balanced accuracy within Time0, "
        "Control and Treated strata. (c) Operational leave-one-donor-proxy-out balanced accuracy for the three sample "
        "accessions uniquely reconciled from raw-count barcodes; 156 unmatched or multi-sample barcodes are "
        "excluded from these fits. The six European PMC official supplementary workbooks passed CRC/SHA-256 and "
        "author sample metadata identified the three uniquely matched samples as scUntr-2 (age 46, female, left), "
        "scCtrl-1 (age 50, male, right) and scGent-2 (age 46, female, left). The official supplement, transparent "
        "peer-review record and GEO/BioSample primary records support one distinct operational donor proxy per "
        "specimen within this three-specimen analysis. scANVI was not evaluated in this leave-donor-proxy refit "
        "analysis because its source-to-target reference mapping was the prespecified external comparator. "
        "Target labels were never used for the source-to-target comparisons in a,b. "
        "Hair and Supporting denote author-label coarse mappings; cells are prediction units and the three "
        "donor proxies are the biological resampling units.",
    )
    para(
        doc,
        "A final mechanism experiment asked whether structured expression co-variation during pretraining, rather "
        "than additional optimization steps alone, changes transfer. We trained a deliberately small two-layer "
        "expression transformer under three matched arms: random initialization, masked-expression pretraining on "
        "unlabeled developing mouse cochlear cells, and identical pretraining on a matched corpus in which every "
        "gene was shuffled independently across cells. The latter preserved marginal expression and the exact "
        "training budget while destroying gene–gene co-expression. Architecture, tokenizer, parameter count, "
        "optimizer, sequence length, seeds and downstream data were matched. Real-corpus pretraining compressed "
        "the human embedding geometry towards lower effective rank (d64: 12.90 versus 33.92 for random "
        "initialization and 30.60 for the shuffled corpus; d128: 27.45 versus 52.94 and 53.28), showing that the "
        "three arms learned measurably different representations."
    )
    para(
        doc,
        "Frozen transfer nevertheless showed small and architecture-dependent effects. For d64, real pretraining "
        "minus random initialization was +1.05 percentage points under random-cell evaluation, +0.44 under "
        "leave-one-sample evaluation and −0.15 under condition-direction evaluation; for d128 the corresponding "
        "contrasts were −0.40, +0.53 and +0.95 points. Against the shuffled-corpus arm, the same six contrasts "
        "were +0.20, +0.84, −0.63, −0.76, +0.26 and +0.55 points. Full supervised adaptation produced a larger "
        "but still conditional pattern. With all labels and d64, real-corpus pretraining reached 50.74% balanced "
        "accuracy versus 45.97% for random initialization and 44.59% for the shuffled corpus; all three pretraining-"
        "seed contrasts were positive for both comparisons (+4.77 and +6.15 points on average). With only 25% of "
        "labels and d128, real-corpus pretraining exceeded the shuffled corpus by 8.72 points in all three seed "
        "clusters, but did not exceed random initialization (−0.96 points). The other architecture–budget "
        "combinations were smaller or directionally mixed (Extended Data Figure 7)."
    )
    para(
        doc,
        "Every arm retained strong task signal under the true labels, with seed-averaged five-fold balanced "
        "accuracy 72.39–77.93% across arms and architectures, whereas 100 global label permutations produced "
        "null means near 19.9% and a minimum "
        "seed-level p value of 0.0099; the result was therefore not a label-leakage or collapsed-output artefact. "
        "A 20,000-replicate donor-like cluster bootstrap over the three pretraining seeds quantified uncertainty, "
        "but an exact two-sided sign-flip test cannot fall below 0.25 with three clusters. The appropriate "
        "conclusion is mechanistic rather than promotional: matched inner-ear pretraining induces structured "
        "representational compression and can stabilise some low-label or small-architecture adaptation regimes, "
        "but it does not create a universal frozen-transfer advantage. This miniature experiment does not "
        "retrain or causally decompose Geneformer or scGPT."
    )
    add_figure(
        doc,
        EXT / "extended_matched_pretraining_ablation.png",
        "Extended Data Figure 7. Matched miniature pretraining ablation. (a) Masked-expression training "
        "trajectories for real and marginals-preserving shuffled inner-ear corpora (mean and s.d. across three "
        "pretraining seeds; log scale). (b) Frozen-head balanced accuracy under random-cell, leave-one-sample "
        "and directed condition evaluation. (c) Balanced accuracy after full supervised adaptation with all "
        "labels or 25% of labels; bars and error bars show mean and s.d. across paired pretraining, fine-tuning "
        "and split seeds. (d) True-label performance compared with the distribution of 100 global label "
        "permutations for each model. The three arms share architecture, tokenizer, parameter count, optimizer, "
        "pretraining step budget and seed. This is a miniature mechanism-controlled causal experiment, not a "
        "causal decomposition of full Geneformer or scGPT pretraining. Source tables and the complete seed-level "
        "manifest are released with the benchmark.",
    )

    doc.add_heading("3. Discussion", level=1)
    para(
        doc,
        "The central result is a change in the level at which the foundation-model boundary is interpreted. In the "
        "present inner-ear tasks, global input loss was governed mainly by the mapping resource and its policy for "
        "multiple human orthologues. After a unique mapping was established, differences among four vocabularies were "
        "small in gene-count terms and did not create a consistent hair-cell-specific deficit. This does not make model "
        "vocabularies irrelevant. Module-level genes can differ, and a larger model with a different tokenizer could "
        "change the result. It does mean that a single comparison of broad vocabulary widths cannot serve as a general "
        "causal explanation for downstream performance."
    )
    para(
        doc,
        "The agreement between NCBI and HCOP among genes classified as single by both resources—99.935% at the "
        "Ensembl level—helps separate resource disagreement from policy disagreement. The lower absolute visibility "
        "under strict HCOP reflects its more conservative treatment of multiple candidates and different coverage. "
        "These are different estimands. Reporting one number as 'the model cannot see 32.4% of genes' would conflate "
        "unresolved symbols, synonyms, non-coding genes, missing orthology, multi-orthology rules and actual vocabulary "
        "membership. The GSE137299 replication across four developmental stages supports the robustness of this "
        "decomposition beyond the small neonatal dataset, while the withheld-marker audit shows why developmental "
        "marker states cannot be treated as immutable gold labels."
    )

    para(
        doc,
        "Human label transfer showed that domain structure must be modeled explicitly. Holding out entire samples "
        "reduced performance relative to random cell splits, and transfer directions differed substantially between "
        "conditions and between tissue and organoid. The lower reverse scGPT condition score and the asymmetric "
        "tissue–organoid results are not explained by token count alone. Differences in class prevalence, maturation, "
        "platform and source laboratory can all contribute. Earlier integration benchmarks likewise found that batch "
        "structure, feature representation and evaluation protocol interact with algorithm ranking [5,10,11]. Our "
        "results extend that principle to fixed versus adapted foundation-model representations and to an organ with "
        "small, developmentally dynamic populations."
    )
    para(
        doc,
        "The supervised analyses distinguish two claims that are frequently conflated. The label-budget curves show "
        "that target-label quantity strongly affects a trainable classification head while the pretrained encoder "
        "remains fixed. The native full-parameter experiments then ask whether updating the model changes the same "
        "task. scGPT exhibited a consistent paired gain, whereas Geneformer did not. This difference is plausible "
        "given model-specific pretraining corpora, input formats, pooling and sensitivity to learning rate, but the "
        "present design cannot identify which component causes it. Our matched miniature ablation shows that "
        "structured inner-ear pretraining can change representational geometry and some low-label adaptation "
        "regimes, yet its frozen-transfer effect is architecture-dependent and inconsistent across domains. This "
        "supports a conditional mechanism while leaving full-scale matched pretraining of the original "
        "Geneformer and scGPT families outside the present experiment."
    )
    para(
        doc,
        "The negative cell-level result constrains practical use. Mapping audits identify systemic information loss "
        "and help compare preprocessing policies, but the global invisible fraction did not rank cells reliably as "
        "correct or incorrect. This is expected if errors depend more on class overlap, poolability, batch state, "
        "sample transfer and pretraining representation than on the fraction of expression filtered out. A warning "
        "system that turns mapping fractions into a small number of universal 'usable/unusable' tiers would therefore "
        "be both miscalibrated and overconfident."
    )

    doc.add_heading("Limitations", level=2)
    bullet(
        doc,
        "The human gEAR-derived expression matrices are processed log-normalized values. We back-transformed them with expm1 before model-specific preprocessing; absolute scores might differ if reprocessed from raw UMI counts.",
    )
    bullet(
        doc,
        "GSE137299 lacked final per-cell author labels in the available GEO files. Its reannotation is a high-confidence marker pseudo-label suitable for size and stage audits, not an author gold standard.",
    )
    bullet(
        doc,
        "The human tissue and organoid datasets share processing and source context. Directional differences should not be interpreted as two independent external validations.",
    )
    bullet(
        doc,
        "One checkpoint per foundation-model family was evaluated. The observed differences combine vocabulary, tokenization, context, architecture, pretraining corpus and pooling and do not identify a single causal factor. The matched three-arm experiment uses small re-trained transformers and therefore tests a miniature mechanism, not the original pretraining processes.",
    )
    bullet(
        doc,
        "The native full-parameter runs used fresh outer partitions relative to the short-context exploratory partitions, but the data object had been inspected previously. The results are transparent native-configuration benchmarks rather than completely prospective validation.",
    )
    bullet(
        doc,
        "Cells are prediction units, model seeds are computational repeats and neither substitutes for biological replicates. Human claims should therefore remain at the level of sample-aware benchmark performance and domain boundaries.",
    )
    bullet(
        doc,
        "The long-context models were trained for a fixed three-epoch budget on one task. Longer training, additional inner-ear datasets or objective-matched fine-tuning could change the absolute rankings.",
    )

    doc.add_heading("4. Conclusion", level=1)
    para(
        doc,
        "We provide a mapping-aware, reproducible benchmark for the use of single-cell foundation models in the inner "
        "ear. The audit separates identifier resolution, orthologue-resource policy, vocabulary membership, model "
        "input construction and supervised adaptation; it shows that mapping resources dominate global expression "
        "visibility, that human label transfer depends strongly on sample and domain direction, and that native-context "
        "full adaptation has model-specific marginal value. A global representability fraction is useful for systemic "
        "auditing but is not a calibrated predictor of individual errors. These conclusions support a transparent "
        "audit resource and label-transfer benchmark. Fixed-weight input interventions and the matched miniature "
        "pretraining experiment are reported as distinct estimands; full-scale matched pretraining of the original "
        "foundation-model families remains a separate target."
    )

    doc.add_heading("5. Methods", level=1)
    doc.add_heading("5.1 Study design and reporting principles", level=2)
    para(
        doc,
        "The study was designed as a methods and bioinformatics benchmark. The unit of prediction was a cell. "
        "Biological or sample structure was respected where known, particularly through leave-one-sample-out evaluation "
        "for the human utricular data. Training seeds, folds and random label subsets were treated as computational "
        "replicates, not biological repeats. Cell-level exploratory correlations were reported as descriptive rank "
        "associations; no threshold was selected from them. Main performance comparisons used balanced accuracy and "
        "macro-F1 rather than ordinary accuracy alone because class prevalence was uneven."
    )
    para(
        doc,
        "Public data were used without new human-subject procedures. The audit and reporting followed four principles: "
        "separate mapping loss from vocabulary loss; distinguish frozen, head-trained and full-model adaptation; keep "
        "sample structure in evaluation wherever possible; and retain negative or heterogeneous results rather than "
        "searching for a single favorable metric."
    )

    doc.add_heading("5.2 Data sources, preprocessing and label audit", level=2)
    para(
        doc,
        "Five datasets were analyzed (Table 1). GSE71982 provided the neonatal mouse hair-cell versus non-hair-cell "
        "pilot with 301 high-confidence cells [1]. GSE137299 provided four developing mouse cochlear stages [2]. "
        "GSE207817 supplied human vestibular sensory epithelial cells with author cell-type and sample labels. "
        "GSE213796 and GSE214099 supplied human inner-ear and inner-ear-organoid cells with author labels [3,4]."
    )
    add_table(
        doc,
        "Table 1. Public datasets and roles in the benchmark.",
        ["Dataset", "Species / material", "Final scale analyzed", "Labels and role"],
        [
            ("GSE71982", "Mouse neonatal inner ear", "301 cells", "High-confidence hair/non-hair and original subsets; small-sample engineering and mapping audit"),
            ("GSE137299", "Mouse cochlea, E14/E16/P1/P7", "30,634 cells", "No final per-cell GEO labels; marker reannotation for scale and stage audits"),
            ("GSE207817", "Human utricular sensory epithelium", "10,195 cells; 1,677 stratified analysis cells", "Author cell type and sample labels; primary human label-transfer and supervised adaptation benchmark"),
            ("GSE213796", "Human adult/fetal inner ear", "15,399 cells; shared-class analysis subsets", "Author labels for tissue-side domain evaluation"),
            ("GSE214099", "Human inner-ear organoids", "50,207 total; 22,742 scRNA-only; shared-class subsets", "Author labels for organoid-side domain evaluation"),
        ],
        widths=[2.6, 4.0, 4.0, 6.0],
        font_size=8.2,
    )
    para(
        doc,
        "The gEAR-distributed H5AD matrices contained processed log-normalized floating-point values. Before "
        "model-specific normalization, values were back-transformed with expm1 to a counts-like scale. This step was "
        "applied consistently and is disclosed as a limitation. Author labels were checked for missingness; all final "
        "labels across the human matrices were present. Raw-matrix barcodes were matched exactly to H5AD barcodes: "
        "65,528 of 65,606 barcodes matched (99.881%), and unmatched cells were not forced into a library."
    )

    doc.add_heading("5.3 Mapping and representability audit", level=2)
    para(
        doc,
        "The NCBI Gene mouse and human gene_info files, NCBI gene_orthologs resource and current symbol/synonym "
        "records formed the primary mapping. For every detected mouse symbol, resolution was classified as exact "
        "symbol, unique synonym, ambiguous synonym or unresolved. The resolved mouse GeneID was then linked to "
        "human orthologue records and classified as mouse symbol unresolved, no human orthologue, multiple human "
        "orthologues or a single human orthologue. Ensembl identifiers were extracted for Geneformer membership and "
        "human symbols for scGPT membership."
    )
    para(
        doc,
        "The g:Orth snapshot was analyzed independently as a sensitivity resource. The 32.4% unmapped set was "
        "decomposed by mouse-symbol resolution, NCBI orthologue state and gene biotype. Because this decomposition "
        "changed the interpretation of the aggregate, all component counts were retained in source data."
    )
    para(
        doc,
        "HCOP human–mouse tables were obtained directly in both six-column and fifteen-column forms [14]. HCOP "
        "mappings were classified as no human, single human or multiple human. Concordance with NCBI was evaluated "
        "only among genes that both resources classified as single. This avoids treating a resource with more "
        "multiple candidates as if it had the same denominator as a resource in which one candidate was retained."
    )
    para(
        doc,
        "For each gene, representability was summarized as categorical inclusion and as expression-weighted "
        "visibility. For cell i, expression-weighted visibility was"
    )
    equation_text(doc, "Vᵢ = Σⱼ∈visible xᵢⱼ / Σⱼ xᵢⱼ")
    para(
        doc,
        "where xᵢⱼ is the normalized expression available as model input for gene j. Hair/non-hair-specific and "
        "cell-type-specific visibility was compared to test whether global numbers concealed a selective loss. "
        "A 10-panel classical hair-cell set was checked for deterministic single-orthologue and vocabulary membership."
    )

    doc.add_heading("5.4 GSE137299 reannotation and stage audit", level=2)
    para(
        doc,
        "Each GEO Normalized_Counts matrix was transposed to a cell-by-gene compressed sparse row matrix without "
        "rescaling. Primary marker panels were drawn from genes discussed and validated in the source cochlear study [2]. "
        "Each gene was z-standardized across cells within a stage; panel scores were the mean standardized expression. "
        "The coarse classes were hair cell, prosensory/supporting, Kölliker organ and cochlear roof. A cell received "
        "a class when its leading score was at least 0.20, it exceeded the next score by 0.20 and at least two primary "
        "panel genes were detected. Roof cells used an OC90-specific absolute rule. All other cells were retained as "
        "low-confidence."
    )
    para(
        doc,
        "Hair cells were secondarily separated into inner and outer hair cells using mutually exclusive marker panels "
        "and the same minimum margin. Cells that did not separate were retained as unresolved rather than relabeled. "
        "Internal validation used mature hair-cell markers deliberately excluded from the primary panels and is reported "
        "as AUROC against the reconstructed class. It is an internal consistency and marker-maturity diagnostic, not "
        "accuracy against missing author labels."
    )

    doc.add_heading("5.5 Foundation models and input construction", level=2)
    para(
        doc,
        "Geneformer-V2-104M and the whole-human scGPT checkpoint were used as local frozen weights [7,8]. Geneformer "
        "mapping used the model's median-normalized rank rule. For each cell, detected genes with available population "
        "median were normalized by total available expression, scaled to 10,000 and divided by the gene median. Genes "
        "were ordered from largest to smallest scaled value and retained up to 4,094 gene tokens, followed by CLS and "
        "EOS tokens for the 4,096-token native ceiling."
    )
    para(
        doc,
        "scGPT used the released whole-human vocabulary and expression binning with the model's 1,200-token sequence "
        "limit [8]. Normalized expression was binned after library scaling. When more than 1,199 genes were available, "
        "a fixed-seed random subset was retained, followed by the model's CLS token. Thus, the two models were not "
        "forced into a shared tokenizer; each was evaluated with its own intended input construction."
    )
    para(
        doc,
        "The native sequence-length audit showed mean inputs of 2,220.1 tokens for Geneformer (median 2,068; P95 "
        "4,096; 15.92% at ceiling) and 1,103.2 tokens for scGPT (median and P95 1,200; 79.49% at ceiling)."
    )

    doc.add_heading("5.6 Frozen-embedding label transfer", level=2)
    para(
        doc,
        "Frozen embeddings were evaluated with k-nearest-neighbour cosine classifiers and balanced logistic "
        "classifiers. Balanced accuracy was the macro-average of class recalls; macro-F1 was the unweighted mean of "
        "class F1 scores. The human utricle analysis used random five-fold, leave-one-sample-out with eight samples "
        "as groups, and bidirectional conditional transfer. The tissue–organoid analysis used shared author classes, "
        "sampling at most 200 cells per domain-by-class stratum, and within-domain leave-sample and directed "
        "cross-domain schemes. The main text reports balanced logistic results; KNN results were retained as a "
        "classifier sensitivity analysis."
    )
    para(
        doc,
        "For the Luca adult-utricle validation, we audited metadata at specimen resolution before any "
        "donor-level wording. All six official supplementary workbooks were CRC-checked and hashed. The "
        "official patient table supplied age, sex, side, hearing/balance assessment and treatment for each "
        "patient-derived scRNA specimen; GEO/BioSample primary records supplied its accession and biological "
        "replicate. Transparent peer review confirmed that bulk and single-cell experiments used different "
        "donors and that control and gentamicin tissues were additional patient-derived utricles. The three "
        "barcode-reconciled analytical units were distinct under these audited records, so each sample ID was "
        "used as an operational donor proxy. The public records do not contain a private medical-record "
        "number; claims were consequently limited to strict leave-one-donor-proxy-out and donor-cluster "
        "resampling within the three analyzed specimens."
    )

    doc.add_heading("5.7 Native-context supervised adaptation", level=2)
    para(
        doc,
        "The native full-parameter experiment updated the complete pretrained encoder or transformer plus a new "
        "dropout-and-linear classification head. Geneformer learning rate was 2×10⁻⁵ and scGPT learning rate was "
        "5×10⁻⁵. Both used AdamW, weight decay 0.01, three epochs, CrossEntropyLoss with label smoothing 0.05, "
        "micro-batch size one and gradient accumulation to an effective batch size of 32. CPU bfloat16 autocast was "
        "used for transformer arithmetic with float master parameters. Gradient norm was clipped at 1.0."
    )
    para(
        doc,
        "Each random seed defined a stratified 70/30 outer split. Geneformer used fresh outer seeds 200–204 "
        "with 4,096-token context; scGPT used fresh seeds 100–104 with 1,200-token context. The outer test "
        "cells were evaluated only after three epochs. Because earlier exploratory work had inspected the data object, "
        "these partitions reduce direct reuse of the earlier short-context partitions but do not constitute a fully "
        "prospective external cohort."
    )
    add_table(
        doc,
        "Table 2. Native-context full-parameter adaptation and matched frozen heads.",
        ["Model / context", "Seeds", "Frozen-head BA (%)", "Full-model BA (%)", "Paired full − head (pp)", "Full accuracy / macro-F1 (%)"],
        [
            ("Geneformer-V2-104M / 4,096", "200–204", "91.07", "92.16 ± 3.64", "+1.09 (−4.22 to +3.14)", "92.34 / 92.36"),
            ("scGPT whole-human / 1,200", "100–104", "82.20", "86.79 ± 2.00", "+4.59 (+2.93 to +7.11)", "87.90 / 87.56"),
        ],
        widths=[4.0, 2.0, 2.7, 2.8, 3.3, 3.3],
        font_size=8.2,
    )
    para(
        doc,
        "Frozen-head label-budget curves used the same native embeddings and balanced logistic classification with "
        "StandardScaler, C=1 and class weighting, over 20 stratified splits. Budgets were 5, 10, 20, 50, 100, 200 or "
        "all available training cells per class. For direct adaptation-depth comparison, the head models were "
        "restricted to the same seeds used by the full-parameter runs."
    )

    doc.add_heading("5.8 Matched miniature pretraining ablation", level=2)
    para(
        doc,
        "This experiment was designed as a mechanism-controlled causal miniature, not as a replacement for "
        "Geneformer or scGPT pretraining. The unlabeled corpus comprised four developmental mouse cochlear stages "
        "from GSE137299. We selected the top 2,000 variable genes at P1 after one-to-one NCBI mouse–human symbol "
        "mapping to genes present in the human matrix. Each cell was represented by its highest-expressed "
        "non-zero genes up to 128 tokens, with gene identity, log-normalized expression and padding mask. Each "
        "architecture used two Transformer encoder layers, four heads for d64 or eight heads for d128, "
        "feed-forward width 2d, dropout 0.1, and 2,002 embeddings for 2,000 genes plus padding and masking. "
        "The three arms for every pretraining seed were random initialization, real-corpus pretraining and "
        "shuffled-corpus pretraining from the same initialization."
    )
    para(
        doc,
        "The shuffled corpus permuted each gene independently across cells, preserving each gene's marginal "
        "distribution while destroying cross-gene covariance and co-expression. Real and shuffled models received "
        "the same shape, optimizer, learning rate 3×10⁻⁴, weight decay 0.01, batch size 128, eight epochs, 20% "
        "masked-token rate and mean-squared-error objective. Pretraining seeds were 11, 12 and 13. Human "
        "evaluation used the raw-UMI GSE207817 object of 1,677 cells, five author cell classes, three fixed "
        "fine-tuning seeds (500–502), two label budgets (all labels or 25% per class), and an eight-epoch "
        "fine-tuning budget. Fine-tuning used AdamW at 1×10⁻⁴, batch size 64, class-weighted cross-entropy and "
        "a new linear head. Random-cell stratified five-fold, leave-one-sample and directed condition evaluation "
        "were kept separate from stochastic 70/30 adaptation splits."
    )
    para(
        doc,
        "Representation geometry was summarized by the entropy effective rank of centered human embeddings. "
        "Statistical pairing held pretraining seed fixed across arms. For each regime and architecture, "
        "cluster means were formed over pretraining seeds, downstream seeds were retained within their "
        "corresponding cluster, and 20,000 percentile cluster bootstraps were computed. Exact two-sided "
        "sign-flip tests over three clusters have a minimum possible p value of 0.25 and were reported only "
        "with that stated resolution. One hundred global label permutations per trained model assessed label "
        "specificity. All values, embeddings, checkpoints, paired contrasts and source data were retained."
    )

    doc.add_heading("5.9 Exploratory representability–correctness association", level=2)
    para(
        doc,
        "For each cell, invisible-expression fraction was one minus expression-weighted visibility under the mapping. "
        "Out-of-fold prediction correctness was compared with this fraction using Spearman rank correlation. "
        "Empirical cumulative distributions were plotted separately for correct and incorrect cells. Because cells "
        "are not independent biological repeats, p values are not used as decisive evidence. The association is shown "
        "to test calibration and direction across datasets, not to estimate a causal effect."
    )

    doc.add_heading("5.10 Software, reproducibility and compute", level=2)
    para(
        doc,
        "Analyses used Python with scikit-learn, SciPy, pandas, Scanpy and PyTorch; plotting used Matplotlib [15]. "
        "Models were run locally on CPU. The full-parameter Geneformer training was computationally intensive and "
        "used multi-process parallelization by seed. Microsoft Visual Studio Build Tools 2022, MSVC 19.44.35230 and "
        "Windows SDK 10.0.26100 were installed and PyTorch Inductor was verified with a minimal compiled function. "
        "The reported native training used the numerically validated eager bfloat16 path. All source tables, scripts, "
        "figure source data and alignment/collision reports are retained."
    )

    doc.add_heading("Data availability", level=1)
    para(
        doc,
        "The analysis uses public data from NCBI GEO accessions GSE71982, GSE137299, GSE207817, GSE213796 and "
        "GSE214099. Model weights and vocabularies were obtained from the official Geneformer and scGPT distributions. "
        "Derived per-gene mapping tables, per-cell visibility tables, reannotation tables, embeddings and benchmark "
        "results are available in the accompanying analysis package. Human and mouse data remain subject to their "
        "original public-data licences and terms.",
    )

    doc.add_heading("Code availability", level=1)
    para(
        doc,
        "Scripts for database auditing, NCBI/g:Orth/HCOP mapping, GSE137299 preparation and reannotation, frozen "
        "embedding evaluation, native-context full-parameter training, native label-budget analysis and figure "
        "generation are included in the accompanying reproducible package. Model and dataset checksums and exact "
        "file manifests are retained with the analysis outputs.",
    )

    doc.add_heading("Author contributions", level=1)
    para(doc, "[Author contribution statements must be completed and verified by the human authors before submission.]", indent=False)

    doc.add_heading("Competing interests", level=1)
    para(doc, "[Competing-interest declarations must be supplied by all authors before submission.]", indent=False)

    doc.add_heading("Funding", level=1)
    para(doc, "[Funding information must be supplied before submission.]", indent=False)

    doc.add_heading("Use of AI-assisted technologies", level=1)
    para(
        doc,
        "AI-assisted technologies were used to help organize the analysis record and prepare an initial English draft. "
        "All computational outputs, statistical interpretations, references, data availability statements and final "
        "manuscript claims must be verified and approved by the human authors, who retain full responsibility.",
        indent=False,
    )

    doc.add_heading("References", level=1)
    verified_refs = [
        "Burns JC, Kelly MC, Hoa M, Morell RJ, Kelley MW. Single-cell RNA-Seq resolves cellular complexity in sensory organs from the neonatal inner ear. Nature Communications. 2015;6:8557. doi:10.1038/ncomms9557.",
        "Kolla L, Kelly MC, Mann ZF, et al. Characterization of the development of the mouse cochlear epithelium at the single cell level. Nature Communications. 2020;11:2389. doi:10.1038/s41467-020-16113-y.",
        "van der Valk WH, van Beelen ESA, Steinhart MR, et al. A single-cell level comparison of human inner ear organoids with the human cochlea and vestibular organs. Cell Reports. 2023;42:112623. doi:10.1016/j.celrep.2023.112623.",
        "van der Valk WH, et al. A single-nucleus transcriptomic atlas of human inner ear development. Nature Neuroscience. 2026;29:2699–2711. doi:10.1038/s41593-026-02432-8.",
        "Song Y, Miao Z, Brazma A, Papatheodorou I. Benchmarking strategies for cross-species integration of single-cell RNA sequencing data. Nature Communications. 2023;14:6495. doi:10.1038/s41467-023-41855-w.",
        "Heumos L, Schaar AC, Lance C, et al. Best practices for single-cell analysis across modalities. Nature Reviews Genetics. 2023;24:550–572. doi:10.1038/s41576-023-00586-w.",
        "Theodoris CV, Xiao L, Chopra A, et al. Transfer learning enables predictions in network biology. Nature. 2023;618:616–624. doi:10.1038/s41586-023-06139-9.",
        "Cui H, Wang C, Maan H, et al. scGPT: toward building a foundation model for single-cell multi-omics using generative AI. Nature Methods. 2024;21:1470–1480. doi:10.1038/s41592-024-02201-0.",
        "Yang F, Wang W, Wang F, et al. scBERT as a large-scale pretrained deep language model for cell type annotation of single-cell RNA-seq data. Nature Machine Intelligence. 2022;4:852–866. doi:10.1038/s42256-022-00534-z.",
        "Luecken MD, Büttner M, Chaichoompu K, et al. Benchmarking atlas-level data integration in single-cell genomics. Nature Methods. 2022;19:41–50. doi:10.1038/s41592-021-01336-8.",
        "Lotfollahi M, Naghipourfar M, Luecken MD, et al. Mapping single-cell data to reference atlases by transfer learning. Nature Biotechnology. 2022;40:121–130. doi:10.1038/s41587-021-01001-7.",
        "Stuart T, Butler A, Hoffman P, et al. Integrating single-cell transcriptomic data across different conditions, technologies, and species. Nature Biotechnology. 2018;36:411–420. doi:10.1038/nbt.4096.",
        "Yates AD, Achuthan P, Akanni W, et al. Ensembl 2024. Nucleic Acids Research. 2024;52:D891–D899. doi:10.1093/nar/gkad1049.",
        "Wright MW, et al. HCOP: a searchable database of human orthology predictions. Briefings in Bioinformatics. 2006;7:174–178. doi:10.1093/bib/bbl030; Yates et al. Updates to HCOP. Briefings in Bioinformatics. 2021;22:bbab155. doi:10.1093/bib/bbab155.",
        "Wolf FA, Angerer P, Theis FJ. SCANPY: large-scale single-cell gene expression data analysis. Genome Biology. 2018;19:15. doi:10.1186/s13059-017-1382-0.",
    ]
    for i, ref in enumerate(verified_refs, 1):
        add_reference(doc, i, ref)
    doc.add_heading("Figure legends and source-data statement", level=1)
    para(
        doc,
        "Full legends accompany each figure in Results. Quantitative source tables for every panel are stored beside "
        "the figure exports. For Figures 4 and 5, seed/fold definitions, decision schemes and uncertainty definitions "
        "are given in the legends and Methods. All figure files were produced in Python/Matplotlib with editable "
        "text in SVG/PDF and 600-dpi TIFF exports. Multi-panel alignment was checked at final size; the final "
        "rendered-PDF audits report no blocking collision failures.",
        indent=False,
        size=10,
    )

    # Configure settings zoom for stricter OOXML validation.
    for zoom in doc.settings.element.xpath("./w:zoom"):
        zoom.set(qn("w:percent"), "100")
    doc.save(DOCX)
    return DOCX


if __name__ == "__main__":
    print(build())
