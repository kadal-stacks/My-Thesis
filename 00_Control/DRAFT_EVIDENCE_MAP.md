# Draft Evidence Map — Proposal v0.2

Generated 27 November 2026 from the existing Thesis Copilot evidence store in read-only mode.

## Retrieval and selection

The existing evidence-list and search commands were inspected and used. Search terms were soft sensor, virtual sensor, air temperature AWS, and residual anomaly. The CLI search is lexical page retrieval, not semantic evidence retrieval. Seventeen records were selected programmatically by matching distinctive excerpts in the existing evidence table to the research concepts and representing four source roles: three Wicaksana records, six Nie records, four Mattera records, and four Zanetta records. The existing context-pack command was run with those 17 IDs. No evidence record was added, edited, promoted, or rejected.

The pack contains 17 records: 9 researcher_verified and 8 source_checked. The context-pack output below retains each record's exact ID, source ID, physical PDF page, source quality, metadata status, evidence type and status, source excerpt, extracted finding, and researcher interpretation. Verified bibliographic metadata is separately mapped below because the pack's Wicaksana title heading is a PDF-metadata placeholder.

## Verified source metadata from the database

| Source file | Source ID (SHA-256) | Verified title | Verified authors | Year | Verified venue | Verified DOI | Metadata status |
|---|---|---|---|---|---|---|---|
| Wicaksana_2022_AWS_ARIMA_MLP.pdf | sha256:7a3ec3aab267fc5678999cc499e356b9946b7bb246d9c8830be6e93af241c921 | Air Temperature Sensor Estimation on Automatic Weather Station Using ARIMA and MLP: Case Study on AWS Serang | Haryas Subyantara Wicaksana; Naufal Ananda; Irvan Budiawan; Bayu Santoso; Roy Handoko; Asep Irwan Maulana; Suciarti; Ari Utoro | 2022 | Ultimatics: Jurnal Teknik Informatika, 14(2), 103-110 | 10.31937/ti.v14i2.2865 | verified |
| Sensor Fault Diagnosis, Isolation, and Accommodation for Heating, Ventilating, and Air Conditioning Systems Based on Soft Sensor.pdf | sha256:5fae66d504b2269e4e6197ca87d56a5ce992bbbee3cc345ed3266b566cc2eb80 | Sensor Fault Diagnosis, Isolation, and Accommodation for Heating, Ventilating, and Air Conditioning Systems Based on Soft Sensor | Lei Nie; Yizhu Ren; Rouhui Wu; Mengying Tan | 2023 | Actuators, 12(10), 389 | 10.3390/act12100389 | verified |
| A Method for Fault Detection and Diagnostics in Ventilation Units Using Virtual Sensors.pdf | sha256:744c3ec0e89c21c97219cf513e8e396fd3beb6a089662939aef489ce6e332757 | A Method for Fault Detection and Diagnostics in Ventilation Units Using Virtual Sensors | Claudio Giovanni Mattera; Joseba Quevedo; Teresa Escobet; Hamid Reza Shaker; Muhyiddine Jradi | 2018 | Sensors, 18(11), 3931 | 10.3390/s18113931 | verified |
| Physics-Constrained Deep Learning Postprocessing of Temperature and Humidity.pdf | sha256:dc03ad040b694e13137865643bfcff1ff7953e54d09cde13b5f4aa005fec34fa | Physics-Constrained Deep Learning Postprocessing of Temperature and Humidity | Francesco Zanetta; Daniele Nerini; Tom Beucler; Mark A. Liniger | 2023 | Artificial Intelligence for the Earth Systems, 2(4) | 10.1175/AIES-D-22-0089.1 | verified |

The source quality value for all four selected sources is pass. Every selected record's metadata verification status is verified.

## Claim-to-evidence map

| Draft claim or use | Evidence IDs | Evidential boundary |
|---|---|---|
| Existing AWS temperature estimation can depend on the channel under evaluation. | f771b9dc-31f7-47d7-b865-94f85f4d41a9; 3d9fe30e-9aa9-4cec-8a2b-3a9bd101f252; 9f1c5d15-3776-4314-93c0-e33696431acf | Direct AWS precedent; ARIMA is univariate and the MLP uses lagged target temperature. It is not an independent cross-check. |
| Soft or virtual sensors can create analytical redundancy, including by excluding the target sensor. | 2cc3c4ee-d125-4e85-8582-dddb06082b43; 149f9be2-e43a-4f7d-865d-28332728df60; 2b928664-ca58-4ad1-835c-eedac81323d1; 8629499f-79ad-41d2-a18b-f440a9fcb9e0 | Target-exclusion examples are HVAC and ventilation methods. They are analogies, not evidence of AWS variable sufficiency. |
| A discrepancy is an inconsistency signal, not by itself proof of sensor failure; thresholds and fault assumptions matter. | 8301dff0-7b09-4476-942e-b29cccb80c41; 105e816e-4ba1-4423-9138-201049611653; e346c5c6-ff41-4c49-a5f8-d776c762e865; b3f7c018-ba6d-4b26-824c-78f4c3338c3b; 03e7a751-a739-4105-9834-17f0baf0eb8f; 5508694a-42b4-41ad-927a-920700f73ba3 | Cross-domain examples include external disturbance, target history in an ARMAX model, threshold requirement, persistence rule, reported false-alarm rate, and single-sensor-fault assumption. None supplies AWS fault ground truth. |
| Meteorological constraints can be included in postprocessing, but their effects and transfer limits must be tested. | 5269eb22-37f0-4c42-afbf-eac1db5a344c; 5a3d6084-784f-42bd-9524-dabbf88a3c15; 0cb45996-94df-467f-a868-ce416b383024; c4af8bf9-9cd8-468c-9a99-47b914de2cd4 | Zanetta et al. concerns weather-forecast postprocessing in Switzerland. It demonstrates analytic constraints and trade-offs, not independent AWS sensor estimation or fault detection. |

## Evidence boundaries

- source_checked and researcher_verified are preserved database labels. This run did not reopen PDFs to reconfirm them.
- An excerpt matching extracted page text does not by itself show that it was checked against the original PDF.
- The records support methodological plausibility and design limits. They do not demonstrate that the proposed AWS estimator will work or that residuals diagnose faults.
- Wicaksana is the direct AWS temperature-estimation source among selected curated records. It uses the target's history.
- Nie and Mattera are HVAC and ventilation analogies.
- Zanetta is meteorological postprocessing, not AWS sensor validation.

## External bibliographic checks used by the draft

Only publisher metadata/abstracts or official guidance pages were checked for these items; no source PDFs were opened.

| Reference | Check and use | Remaining boundary |
|---|---|---|
| Firdaus et al. (2026), LSTM-Based Soft Sensor for Anomaly Detection in AWS Temperature and Humidity Data, GeoScienceEd Journal 7(4), 6122-6128, DOI 10.29303/goescienceed.v7i4.3311. Publisher: https://jpfis.unram.ac.id/index.php/GeoScienceEdu/article/view/3311 | Publisher confirms next-value temperature/humidity estimation, observed-estimated residuals, P95 spike threshold, and two-sided CUSUM for drift. | Abstract does not establish target-temperature-history exclusion or independent verification of every label. This is direct AWS prior art against an absolute novelty claim; full-text comparison remains open. |
| Llugsi et al. (2022), A novel approach for detecting error measurements in a network of automatic weather stations, International Journal of Parallel, Emergent and Distributed Systems 37(4), 425-442, DOI 10.1080/17445760.2021.2022672. Publisher: https://www.tandfonline.com/doi/abs/10.1080/17445760.2021.2022672 | Publisher metadata/abstract indicates use of correlated-station time series for 24-hour air-temperature forecasting and AWS error detection. | Abstract does not settle target-history exclusion or independent fault-label provenance. Publisher page returned 403 when opened, so metadata was checked from the indexed publisher result. |
| Santoso et al. (2023), Predictive Maintenance Automatic Weather Station Sensor Error Detection using Long Short-Term Memory, Ultima Computing: Jurnal Sistem Komputer 15(2), 41-51, DOI 10.31937/sk.v15i2.3403. Publisher: https://ejournals.umn.ac.id/index.php/SK/article/view/3403 | Publisher citation and abstract support AWS sensor-error detection as direct prior art. | Abstract does not establish each model's input independence or independent fault verification; no full text was consulted. |
| World Meteorological Organization (2026), Provisional 2026 edition of WMO-No. 8. Official WMO page: https://community.wmo.int/site/knowledge-hub/programmes-and-initiatives/instruments-and-methods-of-observation-programme-imop/guide-instruments-and-methods-of-observation-wmo-no-8-0/provisional-2026-edition-of-guide-instruments-and-methods-of-observation-wmo-no8 | WMO page last updated 16 November says the provisional edition was submitted for INFCOM-4 approval, scheduled 23-27 November 2026. | Approval outcome as of 27 November was not confirmed from that page; check the latest approved edition before finalizing the proposal. |
| Karniadakis et al. (2021), Physics-informed machine learning, Nature Reviews Physics 3(6), 422-440, DOI 10.1038/s42254-021-00314-5; and Raissi et al. (2019), Physics-informed neural networks, Journal of Computational Physics 378, 686-707, DOI 10.1016/j.jcp.2018.10.045. Publisher pages: https://www.nature.com/articles/s42254-021-00314-5 and https://www.sciencedirect.com/science/article/pii/S0021999118307125 | Publisher records confirm the theory-reference metadata. | These are theory/method references, not AWS sensor-validation evidence. |

## CLI context pack records

Generated: 2026-11-27T08:15:38.242229+00:00
Only selected evidence is included. Verification states are preserved.

### Existing curated evidence record
- Evidence ID: f771b9dc-31f7-47f7-b865-94f85f4d41a9
- Source ID: sha256:7a3ec3aab267fc5678999cc499e356b9946b7bb246d9c8830be6e93af241c921
- File: Wicaksana_2022_AWS_ARIMA_MLP.pdf
- Physical PDF page: 2
- Source SHA-256: 7a3ec3aab267fc5678999cc499e356b9946b7bb246d9c8830be6e93af241c921
- Source quality: pass
- Metadata status: verified
- Evidence status: researcher_verified
- Evidence type: methodology

Source excerpt:
input is only consist of univariate variable.

Extracted finding:
The authors describe the ARIMA estimator as using a single univariate input variable for air-temperature estimation.

Researcher interpretation:
The ARIMA baseline relies on the historical target-temperature series rather than independent meteorological channels. It therefore does not provide an independent estimate for diagnosing faults in that same temperature channel.

---

### Existing curated evidence record
- Evidence ID: 3d9fe30e-9aa9-4cec-8a2b-3a9bd101f252
- Source ID: sha256:7a3ec3aab267fc5678999cc499e356b9946b7bb246d9c8830be6e93af241c921
- File: Wicaksana_2022_AWS_ARIMA_MLP.pdf
- Physical PDF page: 4
- Source SHA-256: 7a3ec3aab267fc5678999cc499e356b9946b7bb246d9c8830be6e93af241c921
- Source quality: pass
- Metadata status: verified
- Evidence status: researcher_verified
- Evidence type: methodology

Source excerpt:
RAW INPUT VARIABLES

Extracted finding:
The MLP input design comprises five AWS variables: air temperature, relative humidity, air pressure, wind speed, and solar radiation intensity. Each variable is represented by three delayed inputs at t-1, t-2, and t-3.

Researcher interpretation:
The MLP is multivariate but includes historical values from the target air-temperature channel. It therefore cannot be treated as an independent temperature estimator when that same channel is being evaluated for faults.

---

### Existing curated evidence record
- Evidence ID: 9f1c5d15-3776-4314-93c0-e33696431acf
- Source ID: sha256:7a3ec3aab267fc5678999cc499e356b9946b7bb246d9c8830be6e93af241c921
- File: Wicaksana_2022_AWS_ARIMA_MLP.pdf
- Physical PDF page: 5
- Source SHA-256: 7a3ec3aab267fc5678999cc499e356b9946b7bb246d9c8830be6e93af241c921
- Source quality: pass
- Metadata status: verified
- Evidence status: researcher_verified
- Evidence type: numerical_finding

Source excerpt:
lagged air temperature data

Extracted finding:
The authors state that the significant MLP inputs are dominated by lagged air-temperature data.

Researcher interpretation:
The selected MLP input set relies heavily on historical air-temperature measurements. This indicates potential dependence on the target channel and makes the estimator unsuitable as an independent cross-check if that same channel is under test. This qualitative observation does not establish causal or supervised predictive importance.

---

## Sensor Fault Diagnosis, Isolation, and Accommodation for Heating, Ventilating, and Air Conditioning Systems Based on Soft Sensor
- Evidence ID: 2cc3c4ee-d125-4e85-8582-dddb06082b43
- Source ID: sha256:5fae66d504b2269e4e6197ca87d56a5ce992bbbee3cc345ed3266b566cc2eb80
- File: Sensor Fault Diagnosis, Isolation, and Accommodation for Heating, Ventilating, and Air Conditioning Systems Based on Soft Sensor.pdf
- Physical PDF page: 2
- Source SHA-256: 5fae66d504b2269e4e6197ca87d56a5ce992bbbee3cc345ed3266b566cc2eb80
- Source quality: pass
- Metadata status: verified
- Evidence status: researcher_verified
- Evidence type: direct_quote

Source excerpt:
A soft sensor [19,20] is an estimation method based on available physical sensors and process parameters to derive the interested physical variables [21,22].

Extracted finding:
The paper defines a soft sensor as an estimation method that uses available physical sensor measurements and process parameters to estimate physical variables of interest.

Researcher interpretation:
In the HVAC SFDIA framework discussed in this paper, a soft sensor estimates the variable associated with a physical sensor using available sensor measurements and process parameters. The estimated value can serve as a virtual measurement to replace the output of a faulty physical sensor. This provides a conceptual basis for virtual sensing applications, although the model architecture, input variables, and prediction performance must be independently validated for other systems.

---

## Sensor Fault Diagnosis, Isolation, and Accommodation for Heating, Ventilating, and Air Conditioning Systems Based on Soft Sensor
- Evidence ID: 149f9be2-e43a-4f7d-865d-28332728df60
- Source ID: sha256:5fae66d504b2269e4e6197ca87d56a5ce992bbbee3cc345ed3266b566cc2eb80
- File: Sensor Fault Diagnosis, Isolation, and Accommodation for Heating, Ventilating, and Air Conditioning Systems Based on Soft Sensor.pdf
- Physical PDF page: 2
- Source SHA-256: 5fae66d504b2269e4e6197ca87d56a5ce992bbbee3cc345ed3266b566cc2eb80
- Source quality: pass
- Metadata status: verified
- Evidence status: researcher_verified
- Evidence type: methodology

Source excerpt:
As a combination of mathematical models, data processing, and software technology methods, the soft sensor employs fault-free data to generate a virtual measurement to replace a real sensor measurement realizing SFDIA.

Extracted finding:
The paper describes soft sensors in the SFDIA context as combining mathematical models, data processing, and software technology methods to use fault-free data to generate virtual measurements that replace real sensor measurements.

Researcher interpretation:
Within the proposed HVAC SFDIA framework, the soft sensor functions as a virtual measurement mechanism. It uses fault-free data to generate an estimated sensor output that can substitute for the measurement of a faulty physical sensor. This allows the system to maintain sensor output availability during fault accommodation. Applying this concept to other systems requires validating the availability of fault-free input data and the predictive capability of the soft sensor model.

---

## Sensor Fault Diagnosis, Isolation, and Accommodation for Heating, Ventilating, and Air Conditioning Systems Based on Soft Sensor
- Evidence ID: 2b928664-ca58-4ad1-835c-eedac81323d1
- Source ID: sha256:5fae66d504b2269e4e6197ca87d56a5ce992bbbee3cc345ed3266b566cc2eb80
- File: Sensor Fault Diagnosis, Isolation, and Accommodation for Heating, Ventilating, and Air Conditioning Systems Based on Soft Sensor.pdf
- Physical PDF page: 10
- Source SHA-256: 5fae66d504b2269e4e6197ca87d56a5ce992bbbee3cc345ed3266b566cc2eb80
- Source quality: pass
- Metadata status: verified
- Evidence status: researcher_verified
- Evidence type: methodology

Source excerpt:
excluding the diagnosed sensor

Extracted finding:
The CNN-BiLSTM-Attention diagnosis soft sensor estimates each diagnosed sensor using the other six sensor channels, explicitly excluding the target sensor from its input.

Researcher interpretation:
This is a direct precedent for target-independent virtual sensing in sensor fault diagnosis. The AWS study must similarly exclude the temperature channel under evaluation and inspect whether any derived predictor indirectly depends on that channel.

---

## Sensor Fault Diagnosis, Isolation, and Accommodation for Heating, Ventilating, and Air Conditioning Systems Based on Soft Sensor
- Evidence ID: b3f7c018-ba6d-4b26-824c-78f4c3338c3b
- Source ID: sha256:5fae66d504b2269e4e6197ca87d56a5ce992bbbee3cc345ed3266b566cc2eb80
- File: Sensor Fault Diagnosis, Isolation, and Accommodation for Heating, Ventilating, and Air Conditioning Systems Based on Soft Sensor.pdf
- Physical PDF page: 15
- Source SHA-256: 5fae66d504b2269e4e6197ca87d56a5ce992bbbee3cc345ed3266b566cc2eb80
- Source quality: pass
- Metadata status: verified
- Evidence status: researcher_verified
- Evidence type: methodology

Source excerpt:
first five continuous data points exceeding the fault threshold

Extracted finding:
The fault-location procedure considers the first five consecutive data points exceeding the fault threshold when determining the onset of the detected fault.

Researcher interpretation:
The study uses temporal persistence rather than relying exclusively on an isolated residual exceedance. This is a relevant precedent for AWS monitoring, although the appropriate persistence window must be determined from the AWS sampling interval and operational requirements.

---

## Sensor Fault Diagnosis, Isolation, and Accommodation for Heating, Ventilating, and Air Conditioning Systems Based on Soft Sensor
- Evidence ID: 03e7a751-a739-4105-9834-17f0baf0eb8f
- Source ID: sha256:5fae66d504b2269e4e6197ca87d56a5ce992bbbee3cc345ed3266b566cc2eb80
- File: Sensor Fault Diagnosis, Isolation, and Accommodation for Heating, Ventilating, and Air Conditioning Systems Based on Soft Sensor.pdf
- Physical PDF page: 17
- Source SHA-256: 5fae66d504b2269e4e6197ca87d56a5ce992bbbee3cc345ed3266b566cc2eb80
- Source quality: pass
- Metadata status: verified
- Evidence status: researcher_verified
- Evidence type: numerical_finding

Source excerpt:
average false alarm rate of 1.57%

Extracted finding:
The study reports an average false alarm rate of 1.57%, a positive-deviation fault detection rate of 96.88%, and a negative-deviation fault detection rate of 96.13%. The average of the two reported detection rates is approximately 96.51%.

Researcher interpretation:
The reported detection performance is obtained under the study's controlled HVAC conditions, simulated bias faults, and single-sensor fault assumption. These values cannot be treated as expected AWS detection performance.

---

## Sensor Fault Diagnosis, Isolation, and Accommodation for Heating, Ventilating, and Air Conditioning Systems Based on Soft Sensor
- Evidence ID: 5508694a-42b4-41ad-927a-920700f73ba3
- Source ID: sha256:5fae66d504b2269e4e6197ca87d56a5ce992bbbee3cc345ed3266b566cc2eb80
- File: Sensor Fault Diagnosis, Isolation, and Accommodation for Heating, Ventilating, and Air Conditioning Systems Based on Soft Sensor.pdf
- Physical PDF page: 8
- Source SHA-256: 5fae66d504b2269e4e6197ca87d56a5ce992bbbee3cc345ed3266b566cc2eb80
- Source quality: pass
- Metadata status: verified
- Evidence status: researcher_verified
- Evidence type: limitation

Source excerpt:
single-sensor faults

Extracted finding:
The experimental fault-diagnosis design addresses single-sensor faults, based on the assumption that simultaneous faults in multiple sensors have low probability.

Researcher interpretation:
The diagnostic performance is conditional on the single-fault assumption. An AWS system may experience correlated failures or multiple affected channels, so this assumption must be examined rather than transferred directly.

---

## A Method for Fault Detection and Diagnostics in Ventilation Units Using Virtual Sensors 
- Evidence ID: 8629499f-79ad-41d2-a18b-f440a9fcb9e0
- Source ID: sha256:744c3ec0e89c21c97219cf513e8e396fd3beb6a089662939aef489ce6e332757
- File: A Method for Fault Detection and Diagnostics in Ventilation Units Using Virtual Sensors.pdf
- Physical PDF page: 2
- Source SHA-256: 744c3ec0e89c21c97219cf513e8e396fd3beb6a089662939aef489ce6e332757
- Source quality: pass
- Metadata status: verified
- Evidence status: source_checked
- Evidence type: methodology

Source excerpt:
For each considered sensor, we train a model to estimate its readings given other sensors in the unit.

Extracted finding:
The authors estimate each selected physical sensor reading from other measurements in the same ventilation unit, creating software redundancy without a second physical sensor.

Researcher interpretation:
This is the basic pattern for a virtual AWS air-temperature estimate: the temperature channel being assessed must be excluded from its predictor set. The paper does not identify which meteorological channels would be sufficient for ambient air temperature; that must be established from the AWS data and meteorological relationships.

---

## A Method for Fault Detection and Diagnostics in Ventilation Units Using Virtual Sensors 
- Evidence ID: 8301dff0-7b09-4476-942e-b29cccb80c41
- Source ID: sha256:744c3ec0e89c21c97219cf513e8e396fd3beb6a089662939aef489ce6e332757
- File: A Method for Fault Detection and Diagnostics in Ventilation Units Using Virtual Sensors.pdf
- Physical PDF page: 13
- Source SHA-256: 744c3ec0e89c21c97219cf513e8e396fd3beb6a089662939aef489ce6e332757
- Source quality: pass
- Metadata status: verified
- Evidence status: source_checked
- Evidence type: research_result

Source excerpt:
the anomalous behavior only lasts for a single day; therefore, this event cannot be classified as a sensor failure, and it could be due to an external disturbance.

Extracted finding:
The authors observe that the anomalous behavior lasts for one day and explicitly refrain from classifying it as a sensor failure, noting that an external disturbance is also possible.

Researcher interpretation:
A disagreement between a physical sensor and its virtual estimate establishes an inconsistency, not necessarily sensor failure. Independent evidence is needed before assigning a fault label.

---

## A Method for Fault Detection and Diagnostics in Ventilation Units Using Virtual Sensors 
- Evidence ID: 105e816e-4ba1-4423-9138-201049611653
- Source ID: sha256:744c3ec0e89c21c97219cf513e8e396fd3beb6a089662939aef489ce6e332757
- File: A Method for Fault Detection and Diagnostics in Ventilation Units Using Virtual Sensors.pdf
- Physical PDF page: 15
- Source SHA-256: 744c3ec0e89c21c97219cf513e8e396fd3beb6a089662939aef489ce6e332757
- Source quality: pass
- Metadata status: verified
- Evidence status: source_checked
- Evidence type: methodology

Source excerpt:
Models ARMAX A and ARMAX B were trained using post-heat-exchanger temperature as endogenous variable

Extracted finding:
The ARMAX models use the post-heat-exchanger temperature as an endogenous variable and other sensor measurements as exogenous inputs.

Researcher interpretation:
Because the target's own historical measurements enter the estimator, these ARMAX variants are not strictly independent virtual measurements. For AWS fault detection, target-channel history may allow persistent faults to propagate into the estimate and reduce residual sensitivity.

---

## A Method for Fault Detection and Diagnostics in Ventilation Units Using Virtual Sensors 
- Evidence ID: e346c5c6-ff41-4c49-a5f8-d776c762e865
- Source ID: sha256:744c3ec0e89c21c97219cf513e8e396fd3beb6a089662939aef489ce6e332757
- File: A Method for Fault Detection and Diagnostics in Ventilation Units Using Virtual Sensors.pdf
- Physical PDF page: 18
- Source SHA-256: 744c3ec0e89c21c97219cf513e8e396fd3beb6a089662939aef489ce6e332757
- Source quality: pass
- Metadata status: verified
- Evidence status: source_checked
- Evidence type: limitation

Source excerpt:
a proper threshold system must be set up to achieve automatic FDD.

Extracted finding:
The authors state that an appropriate threshold system is still required to enable automatic fault detection and diagnostics.

Researcher interpretation:
The paper does not establish a validated threshold that can be transferred to AWS. Threshold selection and evaluation must be conducted using the target system's data and suitable normal and fault evidence.

---

## AIESD220089_proof.pdf
- Evidence ID: 5269eb22-37f0-4c42-afbf-eac1db5a344c
- Source ID: sha256:dc03ad040b694e13137865643bfcff1ff7953e54d09cde13b5f4aa005fec34fa
- File: Physics-Constrained Deep Learning Postprocessing of Temperature and Humidity.pdf
- Physical PDF page: 4
- Source SHA-256: dc03ad040b694e13137865643bfcff1ff7953e54d09cde13b5f4aa005fec34fa
- Source quality: pass
- Metadata status: verified
- Evidence status: source_checked
- Evidence type: methodology

Source excerpt:
five variables and two constraints

Extracted finding:
The study formulates five meteorological variables connected by two analytic physical constraints, leaving three degrees of freedom.

Researcher interpretation:
Physical relationships can reduce the number of independently predicted variables. The AWS study must justify its own variable selection and equations using genuinely independent measurements.

---

## AIESD220089_proof.pdf
- Evidence ID: 5a3d6084-784f-42bd-9524-dabbf88a3c15
- Source ID: sha256:dc03ad040b694e13137865643bfcff1ff7953e54d09cde13b5f4aa005fec34fa
- File: Physics-Constrained Deep Learning Postprocessing of Temperature and Humidity.pdf
- Physical PDF page: 9
- Source SHA-256: dc03ad040b694e13137865643bfcff1ff7953e54d09cde13b5f4aa005fec34fa
- Source quality: pass
- Metadata status: verified
- Evidence status: source_checked
- Evidence type: methodology

Source excerpt:
any kind of equation, as long as it is differentiable, can be included in DL-based postprocessing models.

Extracted finding:
The authors state that differentiable equations can be incorporated into deep-learning postprocessing models as constraints.

Researcher interpretation:
The physical relationship selected for the AWS model must be mathematically well-defined and compatible with the model optimization process. A meteorological rule that does not depend on model outputs cannot automatically function as a training-loss constraint.

---

## AIESD220089_proof.pdf
- Evidence ID: 0cb45996-94df-467f-a868-ce416b383024
- Source ID: sha256:dc03ad040b694e13137865643bfcff1ff7953e54d09cde13b5f4aa005fec34fa
- File: Physics-Constrained Deep Learning Postprocessing of Temperature and Humidity.pdf
- Physical PDF page: 8
- Source SHA-256: dc03ad040b694e13137865643bfcff1ff7953e54d09cde13b5f4aa005fec34fa
- Source quality: pass
- Metadata status: verified
- Evidence status: source_checked
- Evidence type: limitation

Source excerpt:
NMAE starts to increase

Extracted finding:
At sufficiently high values of the physical-loss weighting coefficient, the normalized prediction error begins to increase, illustrating a trade-off between physical consistency and predictive accuracy.

Researcher interpretation:
The physics-loss weight must be tuned empirically. It should not be copied from another study without sensitivity analysis on AWS data.

---

## AIESD220089_proof.pdf
- Evidence ID: c4af8bf9-9cd8-468c-9a99-47b914de2cd4
- Source ID: sha256:dc03ad040b694e13137865643bfcff1ff7953e54d09cde13b5f4aa005fec34fa
- File: Physics-Constrained Deep Learning Postprocessing of Temperature and Humidity.pdf
- Physical PDF page: 9
- Source SHA-256: dc03ad040b694e13137865643bfcff1ff7953e54d09cde13b5f4aa005fec34fa
- Source quality: pass
- Metadata status: verified
- Evidence status: source_checked
- Evidence type: limitation

Source excerpt:
we did not observe

Extracted finding:
The authors report no significant generalization advantage from physical constraints when evaluating unseen temperature extremes.

Researcher interpretation:
Physics-informed training must not be assumed to guarantee robustness under unseen weather conditions. The AWS model should be tested across temporally separated periods and different meteorological regimes.

---
