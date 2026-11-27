# Draft for Magic Lantern developers · unsent

**EOS R5 C 1.1.3.1 VIDEO — has anyone identified the sensor-to-ISP input?**

We compared 312 timed metadata packets from stock Full Frame and Super 35 CRM clips (firmware 1.0.0.1). The RAW rectangles describe the encoded mosaic; SensorInfo gives zero dimensions. We are looking for an observation before the first digital crop on the Cinema EOS side of the R5 C.

1. Has anyone identified the sensor receiver or first ISP input on DIGIC X specifically in R5 C **VIDEO 1.1.3.1**? What established its position relative to cropping, optical-black removal and DMA packing?
2. Is there an existing trace of two stock modes showing active transmitted lines, line period and first-buffer active height/stride for the same frame? How were padding and blanking distinguished?
3. Can an existing Canon diagnostic export provide these observations without running a module or changing registers? If the evidence comes from R5 PHOTO or another build, which parts were independently validated on the R5 C?

A reference, redacted trace, or annotated field description with model, build and units would help. We are asking about existing evidence only.
