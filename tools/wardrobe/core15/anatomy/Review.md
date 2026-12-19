# Forma 1.5 • Human reconstruction evaluation

این بسته برای ارزیابی است. راهنمای اجرا در Guide.txt و START.txt است.
در فرم متوسط ابتدا بند ۷۵ را تعیین کنید و سپس کاپ را تغییر دهید. اگر بند تعیین نشده باشد،
انتخاب کاپ فقط از نزدیک‌ترین بند برای محاسبهٔ هدف استفاده می‌کند و زیرسینه را تغییر نمی‌دهد.
در خلاصه، برجستگی از خط پایه، عرض پایه و فاصلهٔ داخلی بر حسب سانتی‌متر و تخمینی‌اند.
برای مقایسه در پوشهٔ Renders، نام‌های دارای پیشوند old- را کنار نام همسان بدون پیشوند ببینید.
رنگ آبی ست ورزشی مربوط به لباس است. پوشش مات خنثی روی نواحی خصوصی حفظ شده است.
در فرم متوسط، بندهای ۹۰، ۹۵ و ۱۰۰ به هدف نمی‌رسند. جدول برآورد خرید قطعی نیست.
رندر بزرگ‌ترین کاپ‌ها هنوز فرم بیش از حد نوک‌تیز دارد. تماس پیراهن و کت باقی است.
آزمون رابط گرافیکی و ویندوز انجام نشده است.

## Reproduce

Extract into a new folder. Use Blender 4.3.2 and QuickFit.cmd. See Guide.txt.
Select average, set 75 explicitly and compare AA–F in the training outfit. If no band is
set, the cup uses the nearest nominal size as a reference without resizing the torso.
The new summary metrics are estimates. Check Sizes.csv for actual versus requested values.
90B, 95B and 100B saturate near 88.97 cm underbust on this reference body. Do not rely on these
labels for procurement. This limit is lower than in Measurements, to restrict torso expansion.
This is not a validated commercial size chart.

## Visual review

The previous implementation is embedded as Baseline.py plus Reference skin in Fitting.blend.
The old- images use that implementation with the new clearance modifiers disabled.
All frames are actual CPU Cycles renders, matched within each before/after pair.
Training and rear show the whole body. Portrait, face, neck, shoulder, back, chest,
waist, thigh, knee, shin, arm, hand, palm and feet cover local views. Cotton and outer
are outfit checks. The blue sports outfit covers the chest. The neutral opaque modesty
branch is intentionally retained in Human. Technical inspection remains optional.

Face and jaw contours and local pigment changed subtly. The forehead, hairline and eyes still
look synthetic. Neck continuity is reasonable at this distance. Clavicles, elbow folds,
knuckles and nails remain weak. Finger separation is visible in palm. Feet retain the prior
topology. Knees show stronger color variation than arms. The sports silhouette is cleaner
below the bust but high projection profiles still look pointed. The trouser waistband
stands away from the torso in some side views. No visual acceptance is claimed.
Keep this rig as a fitting reference. Compare a licensed scan-derived alternative with
retopology, skin and full garment transfer before selecting the final production base.

## Evidence and scope

Measurements.csv compares an independent numerical implementation on the same anatomical
landmarks before final subdivision. It does not validate landmarks against real subjects.
Morph.csv compares each cup with the uncapped reference at its own band. All distances in cm.
Depth is mean maximum planar distance from the medial-to-lateral chord to sampled anterior
vertices. Root is mean chord length. Gap is distance between medial landmarks. These are
fixed rest-landmark proxies near 118.9 cm, not clinical measurements. The three bust tapes
use the largest convex envelope across levels 118, 119 and 120 cm in rest space.

Before.csv and Smoothed.csv use the same pose at subdivision level 2, 214050 vertices.
Lower ribs use rest heights 104–112.6 cm and under-tape strip uses 110.6 ± 0.6 cm.
Each maximum is relative to that build's reference before selecting a cup, not an AA–F difference.
Material-UV.txt and SurfaceAudit.txt describe texture paths, UV bounds, centroid samples,
seam endpoint RGB distances before compensation, slots and masks. No empty centroid samples
does not exclude visible UV seams or guarantee that every surface shaded as skin.

Regression.txt includes background callbacks, fit, save/reopen, intersection probes and contacts.
The isolated garment pass and the shirt+jacket contact pass have different outfits and sizes.
The latter uses original default sizes. Counts are intersecting polygon pairs, not pixel counts.
Contacts remain at the sleeve, shirt front and layered edges. No dynamic cloth, Windows,
mouse, UI layout or GPU validation was performed.

## Sources and rebuild

See ASSETS.md for MPFB revision 232321450cb8f1090efb30dd70465c6749dc94d6. Additional
bundled core shape targets are CC0 per https://static.makehumancommunity.org/mpfb/faq/is_it_really_free.html .
Targets.json records SHA-256 for each .target.gz relative to MPFB data/targets. The targets
were converted to Blender axes and metres, filtered to body vertices, weighted and masked.
No new third-party human mesh was imported.

Use tools/wardrobe/core15/anatomy on product/virtual-fitting-room. FIT_ROOT must contain
bl_ext/local/mpfb. FIT_OUT is a fresh folder with Renders, the original launcher, thumbnails
and notices. Use blender -b INPUT --python-exit-code 1 -P SCRIPT. Run build.py on the
Measurements Fitting.blend, then render.py and subdivision.py separately on the new Fitting.blend
with OLD=1 for the reference and OLD=0 for the revised build. Run audit.py, contacts.py and
../cm/savecheck.py on the revised file. Repeat savecheck.py on Scratch.blend. Exclude Scratch.blend.
