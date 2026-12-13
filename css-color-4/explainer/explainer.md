# Explainer for CSS Color 4

## Authors:

- Chris Lilley (W3C)

## Participate

- [Issue tracker](https://github.com/w3c/csswg-drafts/issues?q=is%3Aissue+state%3Aopen+label%3Acss-color-4+sort%3Aupdated-desc)

## Table of Contents [if the explainer is longer than one printed page]

[You can generate a Table of Contents for markdown documents using a tool like [doctoc](https://github.com/thlorenz/doctoc).]

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Introduction

CSS Color 4 expands the Web platform beyond sRGB,
and defines color space conversion, color interpolation, and gamut mapping.
This specification is now the normative reference for color
in other CSS specifications, and also in the HTML LS.
It is very widely implemented, and is moving towards W3C Recommendation.

This explainer focuses on **changes** since the previous (2020) TAG reviews: [#488](https://github.com/w3ctag/design-reviews/issues/488) and [#315](https://github.com/w3ctag/design-reviews/issues/315).

## User-Facing Problems

### Limited range of colors

Since the Web started, CSS content creators were restricted to the **narrow-gamut sRGB** color space from 1998;
many everyday colors are outside this gamut and could not be used on the Web.
Meanwhile, since around 2015, wide-gamut displays have become commonplace,
and native apps are able to use all displayable colors.
Several wider-gamut colorspaces have found industry adoption,
but CSS did not support them.

In the image below, the sRGB gamut (the range of colors that can be represented) is the smallest, innermost shape while the outer two
are common wide-gamut spaces - [Display P3](https://www.w3.org/TR/css-color-4/#predefined-display-p3), and [ITU Rec.BT 2020](https://www.w3.org/TR/css-color-4/#predefined-rec2020).
(Both of these are supported in CSS Color 4).
The Display P3 gamut is approximately **50% larger** by volume than that of sRGB, and Rec.BT 2020 is **150%** larger!

[^chroma]: aka chroma or saturation

<figure>

<img src="./images/sRGB-DisplayP3-rec2020-in-Oklab.png"
alt="Three color gamuts, in Oklab color space"
width="600">

<figcaption>

**Interpreting the diagram:** Neutral grays, black and white are in the center of the diagram,
and colorfulness[^chroma] is the distance from this neutral axis.
Hue is the 0° - 360° angle around that neutral axis.    
</figcaption>

</figure>

<!-- ### Generating or adjusting colors

CSS lacked color manipulation functions,
so authors were forced to use server-side preprocessors
which often used the HSL 
In consequence, programatically generated color palettes
often required hand correction before being usable in production. -->



### Low quality color interpolation

The Web platform interpolated colors (for example, in gradients)
directly in the gamma-encoded sRGB space.
As this is not perceptually uniform,
the resulting colors deviated from the expected hue and were typically too dark.

As a work-around, content developers took 
to mixing colors using server-side preprocessors,
for example in [Sass](https://sass-lang.com/). 
This was typically done in the HSL colorspace.
This has well-known usability problems, and is not perceptually uniform.

In the diagram below, the starting and end colors are the same in both rows.
The aim is to create intermediate colors, differing evenly in hue
but maintaining the same lightness and chroma.

The top row interpolates in HSL;
the patches do not have a uniform visual lightness,
and the hues do not look evenly spaced.
The bottom row interpolates in [Oklch](https://www.w3.org/TR/css-color-4/#ok-lab) (which [CSS Color 4 supports](https://www.w3.org/TR/css-color-4/#specifying-oklab-oklch));
the lightness is uniform as is the hue spacing.
ΔEOK2, [defined in CSS Color 4](https://www.w3.org/TR/css-color-4/#color-difference-OK2), is a measure of visual color difference.

<figure>
<img src="./images/hsl-vs-oklch-interpolation.svg"
alt="Interpolation in HSL and in Oklch"
width="600">
</figure>

Interpolating in an industry-standard colorspace like CIE Lab
fixes that, but introduces noticeable and undesirable hue shifts.
Interpolating in the fairly recent Oklab colorspace (supported in CSS Color 4)
fixes all these problems.

The image below, [taken from CSS Images 4](https://drafts.csswg.org/css-images-4/#ex-colorspaces-blue-white), shows the same linear gradient in CIE Lab (purple), sRGB (too dark) and Oklab (correct).

<figure>
<img src="./images/rectangular-fff-01e.png" 
alt="white to blue gradients interpolating in three color spaces"
width="600"/>
</figure>

### Gamut mapping

Generating and manipulating colors in wide gamut spaces
often produces colors which are **too colorful** to be displayed on a given screen
(outside the screen gamut).
This problem has been widely studied in the color science literature
(for an overview, consult [Ján Morovič, _Color Gamut Mapping_, Wiley,
2008](https://onlinelibrary.wiley.com/doi/pdf/10.1002/9780470758922.fmatter))
and is generally solved by producing a similar color of the exact same hue and lightness,
but with less chroma (colorfulness).
The Web platform did not provide this feature,
which is however common in print environments and in native applications.

The image below shows, on the top row, ten color swatches,
all inside sRGB gamut,
evenly spaced around the hue circle in Oklch.
Out of gamut colors were generated
by multiplying chroma (colorfulness) by three.
The second row gamut maps these back inside sRGB;
lightness and hue remain constant
while the chroma for each swatch is the largest that will fit for that hue and lightness.
The third row simply clips the sRGB values,
producing undesirable hue shifts and changing the lightness.

![gamut mapping vs. clipping](./images/gamut-mapping.svg)

Gamut mapping uses the [Ray Trace algorithm](https://www.w3.org/TR/css-color-4/#GMA-Raytrace) from CSS Color 4.

### Goals [or Motivating Use Cases, or Scenarios]

- Solve all of the user-facing problems
- Provide a single, clearly defined sorce of terms, grammars, 
    and algorithms for reference in other CSS and non-CSS specifications

### Non-goals

High Dynamic Range (HDR) colors are out of scope for this specification,
as that area of color science is less mature and changing rapidly.
(A separate specification, CSS Color HDR, is starting to address that aspect).

## User research

[If any user research has been conducted to inform the design choices presented,
discuss the process and findings.
We strongly encourage that API designers consider conducting user research to
verify that their designs meet user needs and iterate on them,
though we understand this is not always feasible.]

## Proposed Approach

[Explain the proposed solution or approach to addressing the identified problem.
Do not include WebIDL in this section.
Show example code using your approach.]

[Where necessary, provide links to longer explanations of the relevant pre-existing concepts and API.
If there is no suitable external documentation, you might like to provide supplementary information as an appendix in this document, and provide an internal link where appropriate.]

[If this is already specced, link to the relevant section of the spec.]

[If spec work is in progress, link to the PR or draft of the spec.]

### Dependencies on non-stable features

[If your proposed solution depends on any other features that haven't been either implemented by
multiple browser engines or adopted by a standards working group (that is, not just a W3C community
group), list them here.]

### Solving [goal 1] with this approach

```js
// Provide example code - not IDL - demonstrating the design of the feature.

// If this API can be used on its own to address a user need,
// link it back to one of the scenarios in the goals section.

// If you need to show how to get the feature set up
// (initialized, or using permissions, etc.), include that too.
```

### Solving [goal 2] with this approach

[If some goals require a suite of interacting APIs, show how they work together to achieve the goals.]

[etc.]

## Alternatives considered

[This should include as many alternatives as you can,
from high level architectural decisions down to alternative naming choices.
If you capture your alternatives as Architectural Decision Records,
use this section to link to the ADRs.]

### [Alternative 1]

[Describe an alternative which was considered.
This alternative may have been part of a prior proposal in the same area,
or it may be new.
If you did any research in evaluating this alternative, discuss it here.]

#### Pros

* [List]

#### Cons

* [List]

#### Reason for rejection

[Why do you feel the cons outweigh the pros?]

### [Alternative 2]

#### Pros

* [List]

#### Cons

* [List]

#### Reason for rejection

[You may not have decided about some alternatives.
Describe them as open questions here, and adjust the description once you make a decision.]

### [Alternative 3]

[etc.]

## Accessibility, Internationalization, Privacy, and Security Considerations

[Highlight any accessibility, internationalization, privacy, and security implications
that have been taken into account during the design process.]

## Stakeholder Feedback / Opposition

[Widely implemented in browsers](https://wpt.fyi/results/css/css-color?label=master&product=chrome%5Bexperimental%5D&product=edge%5Bexperimental%5D&product=firefox%5Bexperimental%5D&product=safari%5Bexperimental%5D&product=ladybird&product=servo) in Chrome, Edge, Firefox, Safari, Ladybird and Servo.

_(Those WPT also cover CSS Color 5)_

<!-- - [Implementor A] : Positive
- [Stakeholder B] : No signals
- [Implementor C] : Negative -->


## References & acknowledgements

[Your design will change and be informed by many people; acknowledge them in an ongoing way! It helps build community and, as we only get by through the contributions of many, is only fair.]

[Unless you have a specific reason not to, these should be in alphabetical order.]

Many thanks for valuable feedback and advice from:

- [Person 1]
- [Person 2]
- [etc.]

Thanks to the following proposals, projects, libraries, frameworks, and languages
for their work on similar problems that influenced this proposal.

- [Framework 1]
- [Project 2]
- [Proposal 3]
- [etc.]


-------------------------------------

Central authoritative reference for color on the Web platform
Referenced by HTML LS (Canvas) and CSS OM
Referenced by CSS Color 5, CSS Images 4 (find others)
Well-tested sample code
Widely used reference implementation

gamut mapping with mid-lightness color inside sRGB. Triple the chromaticity, oog. Show result from naive clipping and from gamut mapping.
Link to https://www.w3.org/TR/css-color-4/#gamut-mapping-intro for introductory material

interpolation, use gradient examples from images-4

oklab/oklch link to https://www.w3.org/TR/css-color-4/#GM-hue-curvature

