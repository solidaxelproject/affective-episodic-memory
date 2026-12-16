# Workflow diagrams

Generated from the code by `schemi/pubblico.py`: only the modules in this repository, with the external services
as black boxes. Dashed arrows: data read; red arrows: fallbacks and re-raised errors.

## W1 Turno della chat

```mermaid
flowchart LR
    classDef nuovo stroke:#4c4,stroke-width:3px
    classDef cambiato stroke:#dc4,stroke-width:3px
    classDef scatola stroke-dasharray:6 3
    classDef collegamento stroke-dasharray:2 2
    classDef dati stroke-width:1px
    W1_01["W1.01 riflesso<br/>ripieghi 1<br/>assorbe 13"]
    W1_02{{"W1.02 framework dell'agente"}}
    class W1_02 scatola
    W1_03["W1.03 riflesso_barra<br/>assorbe 3"]
    W1_04["W1.04 riflesso_cache<br/>ripieghi 3<br/>assorbe 4"]
    W1_05["W1.05 riflesso_comune"]
    W1_06["W1.06 riflesso_firma"]
    W1_07["W1.07 riflesso_fonte<br/>ripieghi 1<br/>assorbe 2"]
    W1_08["W1.08 riflesso_immagini<br/>assorbe 3"]
    W1_09["W1.09 riflesso_memoria<br/>ripieghi 4<br/>assorbe 3"]
    W1_10["W1.10 riflesso_via_emotiva<br/>ripieghi 1<br/>assorbe 3"]
    W1_11["W1.11 riflesso_vettore<br/>ripieghi 1<br/>assorbe 2"]
    W1_12["W1.12 riflesso_riepilogo<br/>ripieghi 5<br/>assorbe 11"]
    W1_13["W1.13 riflesso_metadati<br/>ripieghi 1<br/>assorbe 2"]
    W1_14["W1.14 via_emotiva<br/>ripieghi 1"]
    W1_15{{"W1.15 luxifer"}}
    class W1_15 scatola
    W1_16["W1.16 ponte<br/>ripieghi 1"]
    W1_17{{"W1.17 matrix"}}
    class W1_17 scatola
    W1_18["W1.18 profilo"]
    W1_19["W1.19 steering<br/>ripieghi 1"]
    D20[("D20 diario-riflessi.jsonl")]
    class D20 dati
    D45[("D45 .dormi-richiesto")]
    class D45 dati
    D50[("D50 kv-slots")]
    class D50 dati
    D54[("D54 vettori-spenti")]
    class D54 dati
    D56[("D56 emo-cvec-v2.npz")]
    class D56 dati
    D58[("D58 profili")]
    class D58 dati
    D60[("D60 consegne-memorinvolontaria.json")]
    class D60 dati
    D61[("D61 ore-messaggi.json")]
    class D61 dati
    D63[("D63 riepilogo-fissa.json")]
    class D63 dati
    D64[("D64 master.json")]
    class D64 dati
    D65[("D65 memoria-a-sessione.json")]
    class D65 dati
    D66[("D66 memoria-b.json")]
    class D66 dati
    D67[("D67 riepilogo.json")]
    class D67 dati
    D68[("D68 logRiepilogo.md")]
    class D68 dati
    D69[("D69 .riepilogo-promuovi")]
    class D69 dati
    D71[("D71 .switch-in-corso")]
    class D71 dati
    D77[("D77 DOSI-EMOZIONI.md")]
    class D77 dati
    D80[("D80 diario-via-emotiva.jsonl")]
    class D80 dati
    D81[("D81 via-emotiva-stato.json")]
    class D81 dati
    L_W3>"-> W3 Strumenti dell'agente (alux, qlux, correggicordo)"]
    class L_W3 collegamento
    L_W4>"-> W4 Richiamo nel Lux"]
    class L_W4 collegamento
    W1_16 --> W1_18
    W1_16 -.->|"ripiego"| W1_05
    W1_16 -.->|"ripiego"| W1_11
    W1_16 -->|"http"| W1_15
    W1_18 -.->|"rilancia"| W1_16
    W1_18 -.->|"rilancia"| W1_11
    W1_18 -.->|"rilancia"| W1_14
    W1_01 --> W1_03
    W1_01 --> W1_04
    W1_01 --> W1_05
    W1_01 --> W1_06
    W1_01 --> W1_07
    W1_01 --> W1_08
    W1_01 --> W1_09
    W1_01 --> W1_13
    W1_01 --> W1_12
    W1_01 --> W1_11
    W1_01 --> W1_10
    W1_01 -->|"http"| W1_15
    W1_04 -.->|"ripiego"| W1_01
    W1_04 --> W1_05
    W1_04 --> W1_08
    W1_04 -.->|"ripiego"| W1_12
    W1_04 -->|"http"| W1_15
    W1_04 -->|"http"| W1_17
    W1_05 --> W1_16
    W1_05 --> W1_08
    W1_06 --> W1_08
    W1_07 --> W1_08
    W1_08 --> W1_05
    W1_09 --> W1_05
    W1_09 --> W1_07
    W1_09 --> W1_08
    W1_09 --> W1_13
    W1_09 --> W1_11
    W1_09 --> W1_10
    W1_09 --> W1_19
    W1_09 --> W1_14
    W1_09 -->|"http"| W1_15
    W1_13 --> W1_05
    W1_13 --> W1_07
    W1_13 --> W1_08
    W1_13 -.->|"ripiego"| W1_09
    W1_13 -->|"http"| W1_15
    W1_12 -.->|"ripiego"| W1_01
    W1_12 --> W1_04
    W1_12 --> W1_05
    W1_12 --> W1_08
    W1_12 --> W1_13
    W1_12 --> W1_11
    W1_12 -->|"http"| W1_15
    W1_11 --> W1_16
    W1_11 --> W1_18
    W1_11 --> W1_05
    W1_11 -.->|"ripiego"| W1_09
    W1_11 --> W1_19
    W1_11 -->|"http"| W1_15
    W1_10 --> W1_05
    W1_10 --> W1_07
    W1_10 --> W1_08
    W1_10 -.->|"ripiego"| W1_09
    W1_10 --> W1_13
    W1_10 --> W1_14
    W1_14 --> W1_16
    W1_14 --> W1_18
    W1_14 -->|"http"| W1_15
    W1_02 --> W1_01
    W1_04 --> D50
    W1_05 --> D20
    D54 -.-> W1_05
    W1_09 --> D60
    D20 -.-> W1_09
    W1_11 --> D20
    W1_12 --> D45
    W1_12 --> D63
    W1_12 --> D64
    W1_12 --> D65
    W1_12 --> D66
    W1_12 --> D67
    W1_12 --> D68
    W1_12 --> D69
    D71 -.-> W1_12
    W1_13 --> D61
    W1_14 --> D80
    W1_14 --> D81
    D56 -.-> W1_16
    D58 -.-> W1_18
    D77 -.-> W1_19
    W1_02 --> L_W3
    W1_09 --> L_W4
    W1_11 --> L_W4
    linkStyle 1 stroke:#e44,stroke-width:2px
    linkStyle 2 stroke:#e44,stroke-width:2px
    linkStyle 4 stroke:#e44,stroke-width:2px
    linkStyle 5 stroke:#e44,stroke-width:2px
    linkStyle 6 stroke:#e44,stroke-width:2px
    linkStyle 19 stroke:#e44,stroke-width:2px
    linkStyle 22 stroke:#e44,stroke-width:2px
    linkStyle 42 stroke:#e44,stroke-width:2px
    linkStyle 44 stroke:#e44,stroke-width:2px
    linkStyle 54 stroke:#e44,stroke-width:2px
    linkStyle 60 stroke:#e44,stroke-width:2px
```

## W2 Pensatoio

```mermaid
flowchart LR
    classDef nuovo stroke:#4c4,stroke-width:3px
    classDef cambiato stroke:#dc4,stroke-width:3px
    classDef scatola stroke-dasharray:6 3
    classDef collegamento stroke-dasharray:2 2
    classDef dati stroke-width:1px
    W2_04["W2.04 motore-autonomia<br/>ripieghi 2<br/>assorbe 1"]
    W2_05{{"W2.05 matrix"}}
    class W2_05 scatola
    D21[("D21 appunti-agente.md")]
    class D21 dati
    D39[("D39 .notte-richiesta")]
    class D39 dati
    W2_04 -->|"http"| W2_05
    D21 -.-> W2_04
    D39 -.-> W2_04
```

## W3 Strumenti dell'agente (alux, qlux, correggicordo)

```mermaid
flowchart LR
    classDef nuovo stroke:#4c4,stroke-width:3px
    classDef cambiato stroke:#dc4,stroke-width:3px
    classDef scatola stroke-dasharray:6 3
    classDef collegamento stroke-dasharray:2 2
    classDef dati stroke-width:1px
    W3_01["W3.01 riflesso<br/>assorbe 1"]
    W3_02{{"W3.02 framework dell'agente"}}
    class W3_02 scatola
    W3_03["W3.03 riflesso_memoria<br/>ripieghi 4<br/>assorbe 1"]
    W3_04["W3.04 riflesso_comune"]
    W3_05["W3.05 riflesso_immagini<br/>assorbe 1"]
    W3_06["W3.06 riflesso_firma"]
    W3_07["W3.07 servizio_lux"]
    D20[("D20 diario-riflessi.jsonl")]
    class D20 dati
    L_W1>"-> W1 Turno della chat"]
    class L_W1 collegamento
    L_W4>"-> W4 Richiamo nel Lux"]
    class L_W4 collegamento
    L_W5>"-> W5 Nascita di un ricordo"]
    class L_W5 collegamento
    W3_01 --> W3_04
    W3_01 --> W3_05
    W3_01 --> W3_03
    W3_03 -.->|"ripiego"| W3_01
    W3_03 --> W3_04
    W3_03 --> W3_06
    W3_03 -->|"http"| W3_07
    W3_02 --> W3_01
    W3_04 --> D20
    W3_02 --> L_W1
    W3_03 --> L_W4
    W3_03 --> L_W5
    linkStyle 3 stroke:#e44,stroke-width:2px
```

## W4 Richiamo nel Lux

```mermaid
flowchart LR
    classDef nuovo stroke:#4c4,stroke-width:3px
    classDef cambiato stroke:#dc4,stroke-width:3px
    classDef scatola stroke-dasharray:6 3
    classDef collegamento stroke-dasharray:2 2
    classDef dati stroke-width:1px
    W4_01["W4.01 servizio_lux"]
    W4_02["W4.02 lux_richiamo"]
    W4_03["W4.03 lux_ricombina"]
    W4_04["W4.04 lux_fonti"]
    W4_05["W4.05 lux<br/>ripieghi 1"]
    W4_06["W4.06 lux_base<br/>ripieghi 1"]
    W4_07["W4.07 taglia"]
    W4_08{{"W4.08 embedder"}}
    class W4_08 scatola
    W4_09["W4.09 salienza"]
    W4_10["W4.10 memoria"]
    D1[("D1 lux:archi")]
    class D1 dati
    D2[("D2 lux:archi_fra_ricordi")]
    class D2 dati
    D3[("D3 lux:assi")]
    class D3 dati
    D4[("D4 lux:engrammi")]
    class D4 dati
    D5[("D5 lux:fonti")]
    class D5 dati
    D6[("D6 lux:momenti")]
    class D6 dati
    D7[("D7 lux:orologio")]
    class D7 dati
    D8[("D8 lux:parametri")]
    class D8 dati
    D9[("D9 lux:ponti")]
    class D9 dati
    D10[("D10 lux:richiami")]
    class D10 dati
    D11[("D11 lux:ricordi")]
    class D11 dati
    D12[("D12 lux:salienza_centro")]
    class D12 dati
    D13[("D13 lux:salienza_frasi")]
    class D13 dati
    D14[("D14 lux:salienza_ricordi")]
    class D14 dati
    D15[("D15 lux:salienza_riferimenti")]
    class D15 dati
    D18[("D18 stato-emotivo.json")]
    class D18 dati
    D38[("D38 traduzione-l29.npz")]
    class D38 dati
    W4_05 -.->|"ripiego"| W4_02
    W4_05 -.->|"ripiego"| W4_03
    W4_06 -.->|"ripiego"| W4_03
    W4_06 --> W4_09
    W4_06 -->|"http"| W4_08
    W4_04 --> W4_06
    W4_02 --> W4_05
    W4_02 --> W4_06
    W4_02 --> W4_09
    W4_02 --> W4_07
    W4_03 --> W4_05
    W4_03 --> W4_06
    W4_03 --> W4_02
    W4_03 --> W4_10
    W4_01 --> W4_04
    W4_01 --> W4_02
    W4_01 --> W4_03
    D11 -.-> W4_01
    D4 -.-> W4_01
    D7 -.-> W4_01
    D8 -.-> W4_01
    W4_02 --> D1
    W4_02 --> D10
    W4_02 --> D2
    W4_02 --> D5
    W4_02 --> D9
    D1 -.-> W4_06
    D12 -.-> W4_06
    D13 -.-> W4_06
    D14 -.-> W4_06
    D15 -.-> W4_06
    D18 -.-> W4_06
    D3 -.-> W4_06
    D38 -.-> W4_06
    D4 -.-> W4_06
    D6 -.-> W4_06
    D7 -.-> W4_06
    D8 -.-> W4_06
    linkStyle 0 stroke:#e44,stroke-width:2px
    linkStyle 1 stroke:#e44,stroke-width:2px
    linkStyle 2 stroke:#e44,stroke-width:2px
```

## W5 Nascita di un ricordo

```mermaid
flowchart LR
    classDef nuovo stroke:#4c4,stroke-width:3px
    classDef cambiato stroke:#dc4,stroke-width:3px
    classDef scatola stroke-dasharray:6 3
    classDef collegamento stroke-dasharray:2 2
    classDef dati stroke-width:1px
    W5_01["W5.01 servizio_lux<br/>ripieghi 2"]
    W5_03["W5.03 lux_costruzione"]
    W5_04["W5.04 lux_fonti"]
    W5_05["W5.05 lux_richiamo"]
    W5_06["W5.06 firma_subito<br/>ripieghi 6<br/>assorbe 5"]
    W5_07["W5.07 codice_ricordo"]
    W5_08["W5.08 lux_base<br/>ripieghi 1"]
    W5_09["W5.09 lux<br/>ripieghi 1"]
    W5_10["W5.10 salienza"]
    W5_11{{"W5.11 embedder"}}
    class W5_11 scatola
    W5_12["W5.12 taglia"]
    W5_13{{"W5.13 luxifer"}}
    class W5_13 scatola
    W5_14["W5.14 prepara_messaggi"]
    W5_15["W5.15 firma_se"]
    W5_16["W5.16 profilo"]
    W5_17["W5.17 memoria"]
    W5_18["W5.18 traccia<br/>assorbe 18"]
    D1[("D1 lux:archi")]
    class D1 dati
    D2[("D2 lux:archi_fra_ricordi")]
    class D2 dati
    D3[("D3 lux:assi")]
    class D3 dati
    D4[("D4 lux:engrammi")]
    class D4 dati
    D5[("D5 lux:fonti")]
    class D5 dati
    D6[("D6 lux:momenti")]
    class D6 dati
    D7[("D7 lux:orologio")]
    class D7 dati
    D8[("D8 lux:parametri")]
    class D8 dati
    D9[("D9 lux:ponti")]
    class D9 dati
    D10[("D10 lux:richiami")]
    class D10 dati
    D11[("D11 lux:ricordi")]
    class D11 dati
    D12[("D12 lux:salienza_centro")]
    class D12 dati
    D13[("D13 lux:salienza_frasi")]
    class D13 dati
    D14[("D14 lux:salienza_ricordi")]
    class D14 dati
    D15[("D15 lux:salienza_riferimenti")]
    class D15 dati
    D24[("D24 lux-immagini")]
    class D24 dati
    D25[("D25 coda-firma.jsonl")]
    class D25 dati
    D26[("D26 giornata-firma.jsonl")]
    class D26 dati
    D28[("D28 .ultimo-consolidamento")]
    class D28 dati
    D30[("D30 coda-firma.pos")]
    class D30 dati
    D32[("D32 coda-firma-rotte.jsonl")]
    class D32 dati
    D58[("D58 profili")]
    class D58 dati
    L_W4>"-> W4 Richiamo nel Lux"]
    class L_W4 collegamento
    W5_15 -->|"http"| W5_13
    W5_06 --> W5_15
    W5_06 --> W5_17
    W5_06 --> W5_14
    W5_06 --> W5_16
    W5_06 -->|"http"| W5_01
    W5_06 --> W5_18
    W5_06 -->|"http"| W5_13
    W5_09 -.->|"ripiego"| W5_03
    W5_09 -.->|"ripiego"| W5_05
    W5_08 --> W5_09
    W5_08 -.->|"ripiego"| W5_03
    W5_08 --> W5_10
    W5_08 -->|"http"| W5_11
    W5_03 --> W5_07
    W5_03 --> W5_09
    W5_03 --> W5_08
    W5_03 --> W5_05
    W5_03 --> W5_10
    W5_03 --> W5_12
    W5_04 --> W5_08
    W5_04 --> W5_05
    W5_05 --> W5_09
    W5_05 --> W5_08
    W5_05 --> W5_10
    W5_16 -.->|"rilancia"| W5_06
    W5_01 --> W5_03
    W5_01 --> W5_04
    W5_01 --> W5_05
    D11 -.-> W5_01
    D4 -.-> W5_01
    D7 -.-> W5_01
    D8 -.-> W5_01
    W5_03 --> D1
    W5_03 --> D10
    W5_03 --> D11
    W5_03 --> D2
    W5_03 --> D4
    W5_03 --> D5
    W5_03 --> D7
    W5_03 --> D8
    W5_03 --> D9
    W5_05 --> D1
    W5_05 --> D10
    W5_05 --> D2
    W5_05 --> D5
    W5_05 --> D9
    W5_06 --> D24
    W5_06 --> D26
    W5_06 --> D30
    W5_06 --> D32
    D25 -.-> W5_06
    D28 -.-> W5_06
    W5_08 --> D1
    W5_08 --> D12
    W5_08 --> D13
    W5_08 --> D14
    W5_08 --> D15
    W5_08 --> D3
    W5_08 --> D4
    W5_08 --> D6
    W5_08 --> D7
    W5_08 --> D8
    D58 -.-> W5_16
    W5_06 --> L_W4
    linkStyle 8 stroke:#e44,stroke-width:2px
    linkStyle 9 stroke:#e44,stroke-width:2px
    linkStyle 11 stroke:#e44,stroke-width:2px
    linkStyle 25 stroke:#e44,stroke-width:2px
```

## W6 Notturna

```mermaid
flowchart LR
    classDef nuovo stroke:#4c4,stroke-width:3px
    classDef cambiato stroke:#dc4,stroke-width:3px
    classDef scatola stroke-dasharray:6 3
    classDef collegamento stroke-dasharray:2 2
    classDef dati stroke-width:1px
    W6_02["W6.02 riflesso<br/>ripieghi 2<br/>assorbe 1"]
    W6_03["W6.03 servizio_lux"]
    W6_09["W6.09 lux_notte<br/>ripieghi 1<br/>assorbe 1"]
    W6_10["W6.10 estrai-matrix<br/>assorbe 1"]
    W6_11["W6.11 firma_subito<br/>ripieghi 2<br/>assorbe 3"]
    W6_12["W6.12 sentinella_lux<br/>assorbe 1"]
    W6_13["W6.13 sincronizza-richiami<br/>assorbe 2"]
    W6_14["W6.14 lux<br/>ripieghi 1"]
    W6_15["W6.15 lux_engrammi"]
    W6_16["W6.16 notturna-web<br/>ripieghi 1<br/>assorbe 4"]
    W6_17{{"W6.17 luxifer"}}
    class W6_17 scatola
    W6_18["W6.18 lux_base<br/>ripieghi 2"]
    W6_19["W6.19 lux_richiamo"]
    W6_20["W6.20 memoria"]
    W6_21["W6.21 salienza"]
    W6_22["W6.22 meta_lux"]
    W6_23["W6.23 riflesso_comune"]
    W6_24["W6.24 riflesso_riepilogo<br/>ripieghi 3"]
    W6_25["W6.25 persistenza"]
    W6_26["W6.26 prepara_messaggi"]
    W6_27{{"W6.27 matrix"}}
    class W6_27 scatola
    W6_28["W6.28 riflesso_cache<br/>ripieghi 1<br/>assorbe 2"]
    W6_29["W6.29 riflesso_vettore<br/>assorbe 2"]
    W6_30["W6.30 firma_se"]
    W6_32["W6.32 ponte<br/>ripieghi 1"]
    W6_33["W6.33 profilo"]
    W6_34{{"W6.34 embedder"}}
    class W6_34 scatola
    W6_35["W6.35 traccia<br/>assorbe 18"]
    W6_38["W6.38 steering<br/>ripieghi 1"]
    D1[("D1 lux:archi")]
    class D1 dati
    D2[("D2 lux:archi_fra_ricordi")]
    class D2 dati
    D3[("D3 lux:assi")]
    class D3 dati
    D4[("D4 lux:engrammi")]
    class D4 dati
    D5[("D5 lux:fonti")]
    class D5 dati
    D6[("D6 lux:momenti")]
    class D6 dati
    D7[("D7 lux:orologio")]
    class D7 dati
    D8[("D8 lux:parametri")]
    class D8 dati
    D9[("D9 lux:ponti")]
    class D9 dati
    D10[("D10 lux:richiami")]
    class D10 dati
    D11[("D11 lux:ricordi")]
    class D11 dati
    D12[("D12 lux:salienza_centro")]
    class D12 dati
    D13[("D13 lux:salienza_frasi")]
    class D13 dati
    D14[("D14 lux:salienza_ricordi")]
    class D14 dati
    D15[("D15 lux:salienza_riferimenti")]
    class D15 dati
    D18[("D18 stato-emotivo.json")]
    class D18 dati
    D20[("D20 diario-riflessi.jsonl")]
    class D20 dati
    D25[("D25 coda-firma.jsonl")]
    class D25 dati
    D26[("D26 giornata-firma.jsonl")]
    class D26 dati
    D30[("D30 coda-firma.pos")]
    class D30 dati
    D42[("D42 .notturna-armata")]
    class D42 dati
    D44[("D44 notturna-web-azioni.log")]
    class D44 dati
    D54[("D54 vettori-spenti")]
    class D54 dati
    D56[("D56 emo-cvec-v2.npz")]
    class D56 dati
    D58[("D58 profili")]
    class D58 dati
    D64[("D64 master.json")]
    class D64 dati
    D65[("D65 memoria-a-sessione.json")]
    class D65 dati
    D66[("D66 memoria-b.json")]
    class D66 dati
    D74[("D74 diario-richiami.jsonl")]
    class D74 dati
    D75[("D75 .ultima-sincronia-richiami")]
    class D75 dati
    D77[("D77 DOSI-EMOZIONI.md")]
    class D77 dati
    L_W4>"-> W4 Richiamo nel Lux"]
    class L_W4 collegamento
    L_W5>"-> W5 Nascita di un ricordo"]
    class L_W5 collegamento
    W6_30 -->|"http"| W6_17
    W6_11 --> W6_30
    W6_11 --> W6_20
    W6_11 --> W6_25
    W6_11 --> W6_26
    W6_11 --> W6_33
    W6_11 -->|"http"| W6_03
    W6_11 --> W6_35
    W6_11 -->|"http"| W6_17
    W6_14 -.->|"ripiego"| W6_09
    W6_14 -.->|"ripiego"| W6_19
    W6_14 -.->|"ripiego"| W6_25
    W6_18 --> W6_14
    W6_18 -.->|"ripiego"| W6_09
    W6_18 --> W6_21
    W6_09 --> W6_14
    W6_09 --> W6_18
    W6_09 --> W6_19
    W6_09 --> W6_20
    W6_09 --> W6_21
    W6_19 --> W6_14
    W6_19 --> W6_18
    W6_19 --> W6_21
    W6_16 -->|"http"| W6_27
    W6_25 --> W6_14
    W6_25 -->|"http"| W6_03
    W6_25 -->|"http"| W6_34
    W6_32 --> W6_33
    W6_32 -.->|"ripiego"| W6_23
    W6_32 -.->|"ripiego"| W6_29
    W6_32 -->|"http"| W6_17
    W6_33 -.->|"rilancia"| W6_11
    W6_33 -.->|"rilancia"| W6_32
    W6_02 --> W6_23
    W6_02 --> W6_24
    W6_28 --> W6_23
    W6_28 -->|"http"| W6_17
    W6_23 --> W6_32
    W6_24 -.->|"ripiego"| W6_02
    W6_24 --> W6_28
    W6_24 --> W6_23
    W6_24 --> W6_29
    W6_24 -->|"http"| W6_17
    W6_29 --> W6_32
    W6_29 --> W6_23
    W6_29 -->|"http"| W6_17
    W6_12 --> W6_22
    W6_12 --> W6_35
    W6_03 --> W6_09
    W6_03 --> W6_19
    W6_13 -->|"http"| W6_03
    W6_13 --> W6_35
    D11 -.-> W6_03
    D4 -.-> W6_03
    D7 -.-> W6_03
    D8 -.-> W6_03
    W6_09 --> D1
    W6_09 --> D10
    W6_09 --> D11
    W6_09 --> D2
    W6_09 --> D4
    W6_09 --> D5
    W6_09 --> D7
    W6_09 --> D8
    W6_09 --> D9
    D20 -.-> W6_09
    D26 -.-> W6_09
    D25 -.-> W6_11
    D26 -.-> W6_11
    D30 -.-> W6_11
    D26 -.-> W6_12
    W6_13 --> D75
    D74 -.-> W6_13
    W6_16 --> D42
    W6_16 --> D44
    W6_18 --> D1
    W6_18 --> D12
    W6_18 --> D13
    W6_18 --> D14
    W6_18 --> D15
    W6_18 --> D3
    W6_18 --> D4
    W6_18 --> D6
    W6_18 --> D7
    W6_18 --> D8
    D18 -.-> W6_18
    D1 -.-> W6_19
    D10 -.-> W6_19
    D2 -.-> W6_19
    D5 -.-> W6_19
    D9 -.-> W6_19
    W6_23 --> D20
    D54 -.-> W6_23
    W6_24 --> D66
    D64 -.-> W6_24
    D65 -.-> W6_24
    W6_29 --> D20
    D56 -.-> W6_32
    D58 -.-> W6_33
    D77 -.-> W6_38
    W6_11 --> L_W4
    W6_11 --> L_W5
    W6_13 --> L_W4
    W6_25 --> L_W4
    linkStyle 9 stroke:#e44,stroke-width:2px
    linkStyle 10 stroke:#e44,stroke-width:2px
    linkStyle 11 stroke:#e44,stroke-width:2px
    linkStyle 13 stroke:#e44,stroke-width:2px
    linkStyle 28 stroke:#e44,stroke-width:2px
    linkStyle 29 stroke:#e44,stroke-width:2px
    linkStyle 31 stroke:#e44,stroke-width:2px
    linkStyle 32 stroke:#e44,stroke-width:2px
    linkStyle 38 stroke:#e44,stroke-width:2px
```

## W8 Avvio e spegnimento

```mermaid
flowchart LR
    classDef nuovo stroke:#4c4,stroke-width:3px
    classDef cambiato stroke:#dc4,stroke-width:3px
    classDef scatola stroke-dasharray:6 3
    classDef collegamento stroke-dasharray:2 2
    classDef dati stroke-width:1px
    W8_12{{"W8.12 luxifer"}}
    class W8_12 scatola
    W8_13["W8.13 servizio_lux"]
    W8_14["W8.14 riflesso<br/>assorbe 2"]
    W8_15["W8.15 riflesso_barra<br/>assorbe 3"]
    W8_16["W8.16 riflesso_comune"]
    W8_17["W8.17 riflesso_vettore<br/>assorbe 3"]
    W8_18["W8.18 ponte<br/>ripieghi 1"]
    W8_19["W8.19 traccia<br/>assorbe 18"]
    D20[("D20 diario-riflessi.jsonl")]
    class D20 dati
    D54[("D54 vettori-spenti")]
    class D54 dati
    D99[("D99 riflessioni")]
    class D99 dati
    W8_18 -.->|"ripiego"| W8_17
    W8_18 -->|"http"| W8_12
    W8_14 --> W8_15
    W8_14 --> W8_16
    W8_14 --> W8_17
    W8_14 --> W8_19
    W8_14 -->|"http"| W8_12
    W8_17 --> W8_18
    W8_17 --> W8_16
    W8_17 -->|"http"| W8_12
    W8_13 --> W8_19
    W8_14 --> D99
    W8_16 --> D20
    D54 -.-> W8_16
    W8_17 --> D20
    linkStyle 0 stroke:#e44,stroke-width:2px
```

## W9 Togli-ricordi

```mermaid
flowchart LR
    classDef nuovo stroke:#4c4,stroke-width:3px
    classDef cambiato stroke:#dc4,stroke-width:3px
    classDef scatola stroke-dasharray:6 3
    classDef collegamento stroke-dasharray:2 2
    classDef dati stroke-width:1px
    W9_02["W9.02 lux_engrammi"]
    W9_03["W9.03 sentinella_lux<br/>assorbe 1"]
    W9_04["W9.04 lux_richiamo"]
    W9_05["W9.05 lux_costruzione"]
    W9_06["W9.06 meta_lux"]
    W9_07["W9.07 lux_base"]
    W9_08["W9.08 lux<br/>ripieghi 1"]
    W9_09["W9.09 salienza"]
    W9_10["W9.10 traccia<br/>assorbe 18"]
    D1[("D1 lux:archi")]
    class D1 dati
    D2[("D2 lux:archi_fra_ricordi")]
    class D2 dati
    D3[("D3 lux:assi")]
    class D3 dati
    D4[("D4 lux:engrammi")]
    class D4 dati
    D5[("D5 lux:fonti")]
    class D5 dati
    D6[("D6 lux:momenti")]
    class D6 dati
    D7[("D7 lux:orologio")]
    class D7 dati
    D8[("D8 lux:parametri")]
    class D8 dati
    D9[("D9 lux:ponti")]
    class D9 dati
    D10[("D10 lux:richiami")]
    class D10 dati
    D11[("D11 lux:ricordi")]
    class D11 dati
    D12[("D12 lux:salienza_centro")]
    class D12 dati
    D13[("D13 lux:salienza_frasi")]
    class D13 dati
    D14[("D14 lux:salienza_ricordi")]
    class D14 dati
    D15[("D15 lux:salienza_riferimenti")]
    class D15 dati
    D26[("D26 giornata-firma.jsonl")]
    class D26 dati
    W9_08 -.->|"ripiego"| W9_04
    W9_07 --> W9_09
    W9_05 --> W9_07
    W9_05 --> W9_04
    W9_02 --> W9_05
    W9_02 --> W9_04
    W9_04 --> W9_08
    W9_04 --> W9_07
    W9_04 --> W9_09
    W9_03 --> W9_06
    W9_03 --> W9_10
    D26 -.-> W9_03
    D1 -.-> W9_04
    D10 -.-> W9_04
    D2 -.-> W9_04
    D5 -.-> W9_04
    D9 -.-> W9_04
    W9_05 --> D1
    W9_05 --> D10
    W9_05 --> D11
    W9_05 --> D12
    W9_05 --> D13
    W9_05 --> D14
    W9_05 --> D15
    W9_05 --> D2
    W9_05 --> D3
    W9_05 --> D4
    W9_05 --> D5
    W9_05 --> D6
    W9_05 --> D7
    W9_05 --> D8
    W9_05 --> D9
    D1 -.-> W9_07
    D12 -.-> W9_07
    D13 -.-> W9_07
    D14 -.-> W9_07
    D15 -.-> W9_07
    D3 -.-> W9_07
    D4 -.-> W9_07
    D6 -.-> W9_07
    D7 -.-> W9_07
    D8 -.-> W9_07
    linkStyle 0 stroke:#e44,stroke-width:2px
```

## W10 Dashboard e pagine

```mermaid
flowchart LR
    classDef nuovo stroke:#4c4,stroke-width:3px
    classDef cambiato stroke:#dc4,stroke-width:3px
    classDef scatola stroke-dasharray:6 3
    classDef collegamento stroke-dasharray:2 2
    classDef dati stroke-width:1px
    W10_02["W10.02 lux3d"]
    W10_03["W10.03 notturna-web<br/>ripieghi 12<br/>assorbe 10"]
    W10_10["W10.10 lux_richiamo"]
    W10_11["W10.11 lux_base"]
    W10_12{{"W10.12 prove"}}
    class W10_12 scatola
    W10_13["W10.13 lux_costruzione"]
    W10_14{{"W10.14 embedder"}}
    class W10_14 scatola
    W10_15["W10.15 taglia"]
    W10_16["W10.16 meta_lux"]
    W10_17{{"W10.17 luxifer"}}
    class W10_17 scatola
    W10_18{{"W10.18 matrix"}}
    class W10_18 scatola
    W10_19["W10.19 lux<br/>ripieghi 1"]
    W10_20["W10.20 salienza"]
    D1[("D1 lux:archi")]
    class D1 dati
    D2[("D2 lux:archi_fra_ricordi")]
    class D2 dati
    D3[("D3 lux:assi")]
    class D3 dati
    D4[("D4 lux:engrammi")]
    class D4 dati
    D5[("D5 lux:fonti")]
    class D5 dati
    D6[("D6 lux:momenti")]
    class D6 dati
    D7[("D7 lux:orologio")]
    class D7 dati
    D8[("D8 lux:parametri")]
    class D8 dati
    D9[("D9 lux:ponti")]
    class D9 dati
    D10[("D10 lux:richiami")]
    class D10 dati
    D12[("D12 lux:salienza_centro")]
    class D12 dati
    D13[("D13 lux:salienza_frasi")]
    class D13 dati
    D14[("D14 lux:salienza_ricordi")]
    class D14 dati
    D15[("D15 lux:salienza_riferimenti")]
    class D15 dati
    D28[("D28 .ultimo-consolidamento")]
    class D28 dati
    D42[("D42 .notturna-armata")]
    class D42 dati
    D44[("D44 notturna-web-azioni.log")]
    class D44 dati
    D45[("D45 .dormi-richiesto")]
    class D45 dati
    D50[("D50 kv-slots")]
    class D50 dati
    D54[("D54 vettori-spenti")]
    class D54 dati
    L_W4>"-> W4 Richiamo nel Lux"]
    class L_W4 collegamento
    W10_19 -.->|"ripiego"| W10_10
    W10_02 --> W10_11
    W10_02 --> W10_13
    W10_02 --> W10_10
    W10_11 --> W10_20
    W10_11 -->|"http"| W10_14
    W10_10 --> W10_19
    W10_10 --> W10_11
    W10_10 --> W10_20
    W10_10 --> W10_15
    W10_03 --> W10_16
    W10_03 -->|"http"| W10_14
    W10_03 -->|"http"| W10_17
    W10_03 -->|"http"| W10_18
    W10_03 -->|"http"| W10_12
    W10_03 --> D42
    W10_03 --> D44
    W10_03 --> D45
    W10_03 --> D54
    D28 -.-> W10_03
    D50 -.-> W10_03
    D1 -.-> W10_10
    D10 -.-> W10_10
    D2 -.-> W10_10
    D5 -.-> W10_10
    D9 -.-> W10_10
    D1 -.-> W10_11
    D12 -.-> W10_11
    D13 -.-> W10_11
    D14 -.-> W10_11
    D15 -.-> W10_11
    D3 -.-> W10_11
    D4 -.-> W10_11
    D6 -.-> W10_11
    D7 -.-> W10_11
    D8 -.-> W10_11
    W10_03 --> L_W4
    linkStyle 0 stroke:#e44,stroke-width:2px
```

## W11 Servizi di contorno

```mermaid
flowchart LR
    classDef nuovo stroke:#4c4,stroke-width:3px
    classDef cambiato stroke:#dc4,stroke-width:3px
    classDef scatola stroke-dasharray:6 3
    classDef collegamento stroke-dasharray:2 2
    classDef dati stroke-width:1px
    W11_17["W11.17 avatar-emotivo<br/>ripieghi 1<br/>assorbe 1"]
    W11_26["W11.26 avatar-watcher<br/>assorbe 1"]
    W11_31["W11.31 memoria"]
    D16[("D16 emozioni.json")]
    class D16 dati
    D17[("D17 eutimia.json")]
    class D17 dati
    D18[("D18 stato-emotivo.json")]
    class D18 dati
    D16 -.-> W11_17
    D17 -.-> W11_17
    D18 -.-> W11_17
    D18 -.-> W11_26
```
