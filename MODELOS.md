# Download the analysis models

Choose **Download models** in Matches. Pizarra checks each download against the [SHA-256 manifest](analytics/models_manifest.json). If a download fails, check your connection and free space, then retry.

Player and pitch detectors come from [Roboflow Sports](https://github.com/roboflow/sports/tree/42c80c06b6b65a7f89455b89fe31cdf4c38ba227/examples/soccer). SigLIP and optional movement models use the [shared Pizarra model release](https://github.com/aulafy/pizarra-app-mac/releases/tag/modelos-v1). Weights are downloaded separately and have their own licensing terms.

## Windows shirt number suggestions

The installer obtains PP-OCRv4 recognition weights from the pinned rapidocr-onnxruntime 1.4.4 package. The reader runs with ONNX Runtime on the CPU. Review suggestions in the match video. Agreement across frames is a filter, not a measure of accuracy. Suggestions are stored separately from confirmed identities.
