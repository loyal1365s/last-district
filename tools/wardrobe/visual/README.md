# QuickFit 1.3 source and evidence

Use Blender 4.3.2 with FIT_OUT pointing at a new absolute output directory.
Create Thumbnails and Renders inside it. Use blender -b INPUT --python-exit-code 1 -P SCRIPT.
Start with the unmodified QuickFit 1.2 Fitting.blend. Keep 1.2 in a different folder.

1. Run split.py on 1.2. The two sports islands keep all 17 keys including Basis. Origin IDs remap all old binding indices against the concatenated meshes. Run cards.py on Split.blend and skin.py on Split.blend.
2. Run finish.py on Skin.blend to create the initial Fitting.blend without anchors. Run correct.py on this preliminary file to generate anchors.json. Run swatches.py on the preliminary file. Run finish.py on Skin.blend again. This embeds sparse corrections. The build always reads its editable source from the visual directory.
3. Run check.py, evidence.py and outfits.py separately on Fitting.blend. Copy Start.py, QuickFit.cmd, START.txt and the original Vazirmatn.ttf and OFL.txt from app/FittingRoom/Content/Locale beside Fitting.blend. Keep the thumbnail directory. Do not ship intermediates.

## Material editing

The existing CC0 source is young_lightskinned_female_diffuse3.png, 2048 × 2048 RGB color input. Skin_NormalGL and Skin_Roughness are 1024 × 1024 non-color inputs. All three are packed 8-bit PNG images and can be unpacked in Blender. The Human shader combines these with a Dermis point color field, a Complexion color multiplier, UV noise, micro bump and subsurface scattering. RGB encodes regional tint and alpha encodes roughness variation. Paint this field on Forma and Legs or edit skin.py. Regional weights are smooth bind-pose approximations. The five tones share one source albedo. They are artistic variations, not five measured skin scans.

## Layering and validation

The metadata in style.json extends the existing catalog and compatibility matrix from 1.2. Cards use a square 192 px render from each actual asset. The base colors use separate renders. The sports top and leggings are separate objects. The replacement garment hides the covered base entirely. The uncovered sports base always stays visible because the original body lacks some surfaces under the kit. The standalone cold-start file contains no retired game assets.

Corrections use local offsets interpolated in body-control space near sampled fits. They apply only to matching garment sizes and active layers. An additional normal displacement provides jacket clearance. The diagnostic uses Blender's evaluated viewport surfaces and excludes inactive items. It does not exclude active hair, shoes, jackets or undershirts. Contact is not a measure of penetration depth. It does not measure continuous movement or prove visual quality. Base colors, skin and catalog renders use Cycles. No Windows GUI screenshot is included.
