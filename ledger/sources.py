"""The official texts Episode 1 is built on: where each comes from, what kind of text it is, and how to fetch it.

Two of the official sites refuse scripts: EUR-Lex answers with an empty bot-check page, and Hong Kong's e-Legislation
site needs a browser. MiCA comes from the EU Publications Office instead (same text, CELEX 32023R1114), and Cap. 656
from e-Legislation's own bulk XML on data.gov.hk.
"""
from __future__ import annotations

from dataclasses import dataclass, field

EU, HK, SG = "EU", "HK", "SG"
REGULATOR_NAMES = {EU: "EU (MiCA)", HK: "Hong Kong (HKMA)", SG: "Singapore (MAS)"}

MAS_2026 = ("https://www.mas.gov.sg/-/media/mas-media-library/publications/consultations/pd/2026/"
            "sept-2026_consultation-paper-on-proposed-amendments-to-ps-act-for-stablecoins-regulation/")


@dataclass(frozen=True)
class Source:
    key: str
    regulator: str
    title: str
    kind: str          # law | guideline | policy | proposal
    url: str
    file: str          # name under data/ep01/raw/
    headers: dict = field(default_factory=dict)
    member: str = ""   # for a zip: the file inside it


SOURCES: list[Source] = [
    Source("mica", EU, "MiCA, Regulation (EU) 2023/1114 on markets in crypto-assets", "law",
           "https://publications.europa.eu/resource/celex/32023R1114", "mica.xhtml",
           headers={"Accept": "application/xhtml+xml", "Accept-Language": "eng"}),
    Source("cap656", HK, "Stablecoins Ordinance (Cap. 656), version of 10 September 2026", "law",
           "https://resource.data.one.gov.hk/doj/data/hkel_c_leg_cap_601_cap_end_en.zip", "cap656.xml",
           member="cap_656_en_c\\cap_656_20260910000000_en_c.xml"),
    Source("hkma_gl", HK, "HKMA Guideline on Supervision of Licensed Stablecoin Issuers", "guideline",
           "https://www.hkma.gov.hk/media/eng/doc/key-functions/ifc/stablecoin-issuers/"
           "Guideline_on_supervision_of_licensed_stablecoin_issuers_eng.pdf", "hkma_guideline.pdf"),
    Source("mas2023", SG, "MAS Response to Consultation on Stablecoins Regulation (15 August 2023)", "policy",
           "https://www.mas.gov.sg/-/media/mas-media-library/publications/consultations/pd/2023/"
           "response-to-consultation-on-stablecoins-regulation_15aug2023.pdf", "mas_2023_response.pdf"),
    Source("mas2026", SG, "MAS Consultation on Proposed Amendments to the PS Act for Stablecoins Regulation "
           "(September 2026)", "proposal",
           MAS_2026 + "consultation-paper-on-proposed-amendments-to-ps-act-for-stablecoins-regulation_vfinal.pdf",
           "mas_2026_consultation.pdf"),
    Source("psa_proposed", SG, "Payment Services Act 2019 with the proposed stablecoin amendments (MAS, Annex C, "
           "September 2026)", "proposal",
           MAS_2026 + "annex-c_consolidated-ps-act-amendment_vfinal.pdf", "psa_proposed_annex_c.pdf"),
]

BY_KEY = {s.key: s for s in SOURCES}
