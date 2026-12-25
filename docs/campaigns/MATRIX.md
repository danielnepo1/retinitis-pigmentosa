# Matrix · Retina in cutting

Matrix helps locate the tissue under discussion when consulting a campaign. The cut represents the organization of the layers and has didactic purpose. The layout of cells, their proportions and contacts between fibers are illustrations. The seed of the design is fixed and independent of the seeds of the simulations.

## How to explore

At the initial position, the blue base represents the retinal pigment epithelium (RPE). The circles in cyan and the cones in amber have the outer segments facing the RPE. Müller glia in green crosses the fabric. Lavender cells and fibers represent part of the inner face neural circuit.

- To rotate, drag or use arrow keys with focus on drawing. To zoom in and out, use the mouse rod, clamp or keys `+` and `-`. The key `Home` restores the camera.
- Select a cell or its caption to focus on the corresponding layer. In narrow screens and very inclined observation angles, the subtitles come out of the drawing to release the view.
- The cutting control removes rows in depth, from six to one. The operation does not modify the results, the thickness of the tissue or the number of samples.

## What the numbers indicate

The two IDUA readings are the [median regional expression](EVIDENCE.md#idua-map) of healthy RPE, in counts per million (CPM). The area of each region and the variation between cells are not available in the aggregate. The numbers are separated from geometry to preserve that distinction. A missing value appears as “Away”. Zero remains zero.

The time selected by the panel identifies the simulation step. Regional measurements are static. Changing time does not alter anatomy or interpolate medians. Colors identify structures and do not measure activity, survival, regeneration or vision. No result of this figure allows predicting the individual clinical response.

## Integration and reproduction

[The module](../../retina_campaigns/web/matrix.js) export `createRetina(container, onSelect)`. The element needs to have defined width and height. Callback informs the key of the selected layer. The panel is responsible for applying the selection.

| Operation | Behavior |
|---|---|
| `set({layer, cut, time, values})` | Partial update. The accepted layers are `all`, `rpe`, `rods`, `cones`, `glia` and `neural`. The depth ranges from 0 to 1 and the step from 0 to 4. |
| `values` | With `null`- Hiding the measurements. An object with `macula` and `temporal` provides the two values, each numerical or null. |
| `reset()` | Restores orientation and zoom, preserving selection and data. |
| `dispose()` | Releases graphical features, cancels redesign and removes viewer. |

The scene uses WebGL 2 with [Three.js 0.169.0](https://www.npmjs.com/package/three/v/0.169.0) distributed locally under [MIT license](../../retina_campaigns/web/three-LICENSE.txt). Without WebGL 2, 2D cutting uses the same anatomical profiles designed in Canvas and maintains selection, rotation, depth and zoom. No external features are loaded by the module.

For manual checking, open the Chromium page, select cones, take the cut to the extreme and go back to the beginning with the camera. Check out a null reading and another zero reading. Repeat with disabled WebGL and width of 355 pixels. The alternative version indicates “Courte 2D” on the screen.
