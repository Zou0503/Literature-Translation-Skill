# 双语对照测试（Dencks 2025，定义段落区间）

- 输入：`1_Stefanie Dencks_2025_Super-Resolution_Ultrasound_From_Data_Acquisition_and_Motion_Correction_to_Localization_Tracking_and_Evaluation.pdf`（19 页 IEEE 双栏）
- 范围（scope）：标题、摘要、索引词、第 I 节引言前两段、图 1–3 图注，共 8 个逻辑段落（P-001–P-008）
- 术语表：运行时生成 `glossary.json`（34 条锁定 + 2 条 pending）
- 自检：`check_fidelity.py`，8 段中 2 段标记（P-005、P-007），报告见 `fidelity_report.json`

[P-001] Super-Resolution Ultrasound: From Data Acquisition and Motion Correction to Localization, Tracking, and Evaluation | 超分辨超声：从数据采集与运动校正到定位、跟踪与评估

[P-002] Abstract—Super-resolution ultrasound (SRUS) imaging through localizing and tracking microbubbles (MBs), also known as ultrasound localization microscopy (ULM), has achieved unprecedented resolution in deep tissue in vivo.… | 摘要——通过定位与跟踪微泡（MB）实现的超分辨超声（SRUS）成像，亦称超声定位显微成像（ULM），已在深部组织在体成像中取得前所未有的分辨率。……（全文见 bilingual_records.json）

[P-003] Index Terms— Benchmarking, clutter removal, data acquisition, localization, microbubble (MB) contrast agents, motion correction, super-resolution ultrasound (SRUS), tracking, ultrasound localization microscopy (ULM). | 索引词——基准评估，杂波抑制，数据采集，定位，微泡（MB）造影剂，运动校正，超分辨超声（SRUS），跟踪，超声定位显微成像（ULM）。

[P-004] Microvascular structure and flow are closely linked to tissue function.… | 微血管结构与血流和组织功能密切相关。……（含引用标记 [1]、[2]，已保留）

[P-005] Super-resolution ultrasound (SRUS) through localizing and tracking individual MBs, also known as ultrasound localization microscopy (ULM), has been developed over the past 14 years.… | 通过定位与跟踪单个微泡（MB）实现的超分辨超声（SRUS），亦称超声定位显微成像（ULM），已发展了 14 年。…… [需人工确认: 译文多出原文没有的否定: 译文含 1 处否定标记（"无法比拟"对应原文 unparalleled，属隐含否定的显性译出，建议裁决为可接受）]

[P-006] Fig. 1. Preclinical ULM image of a mouse's brain based on 150 000 plane wave compound images acquired with an L35-16vX transducer on a Vantage 256 system.… | 图 1. 基于 L35-16vX 换能器在 Vantage 256 系统上采集的 150 000 幅平面波复合图像得到的临床前小鼠脑部 ULM 图像。……

[P-007] Fig. 2. Three-dimensional preclinical transcutaneous ULM image of a rabbit's kidney.… | 图 2. 临床前经皮兔肾三维 ULM 图像。…… [需人工确认: 译文多出原文没有的否定: 译文含 1 处否定标记（"不同视图"中的"不"对应原文 separate，属误报噪声，建议裁决为可接受）]

[P-008] Fig. 3. (a) and (c) Healthy and (b) and (d) metastatic human lymph node imaged with a 14L5 transducer on a Siemens Acuson Sequoia system.… | 图 3.（a）、（c）健康与（b）、（d）转移性人淋巴结，采用 14L5 换能器在 Siemens Acuson Sequoia 系统上成像。……（1274 帧/32 Hz、2404 帧/15 Hz 等数值与单位已逐项保留）

## 剔除登记（omitted_blocks，共 6 类）

奇数页刊名跑题、偶数页作者跑题、IEEE Xplore 授权下载页脚、版权声明行、DOI 行、第 1 页收稿/基金/伦理/单位脚注块。详见 bilingual_records.json。
