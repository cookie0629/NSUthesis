# OCCT 来源、本体与测试题人工复核包

生成日期：2026-10-30。以下定位和引文由程序比对固定版本 OCCT 原文；内容判断尚待学生复核。
核查时请记录认可、修改或驳回的编号及理由；不要把待复核状态直接改为已通过。
正式冻结前，来源、概念、关系及测试题的 `human_review_status` 或 `review_status` 需要按实际判断更新；通过时还须记录 `human_reviewer` 与带时区的 `human_reviewed_at`。

## 1. 来源与许可（17 项）

核对官方固定提交、文件头许可声明、原文用途和每来源至少一个片段。许可正文在 `references/literature/verification/`。

| 来源 ID | 官方原文 | 本地文件 | 片段数 | 人工状态 |
| --- | --- | --- | ---: | --- |
| occt_geom_bspline_surface | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/Geom/Geom_BSplineSurface.hxx) | `data/raw/occt-7.9.0/Geom_BSplineSurface.hxx` | 5 | pending_human_review |
| occt_geom_surface | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/Geom/Geom_Surface.hxx) | `data/raw/occt-7.9.0/Geom_Surface.hxx` | 7 | pending_human_review |
| occt_points_to_bspline_surface | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/GeomAPI/GeomAPI_PointsToBSplineSurface.hxx) | `data/raw/occt-7.9.0/GeomAPI_PointsToBSplineSurface.hxx` | 5 | pending_human_review |
| occt_geomabs_shape | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/GeomAbs/GeomAbs_Shape.hxx) | `data/raw/occt-7.9.0/GeomAbs_Shape.hxx` | 1 | pending_human_review |
| occt_brep_tool | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRep/BRep_Tool.hxx) | `data/raw/occt-7.9.0/BRep_Tool.hxx` | 6 | pending_human_review |
| occt_brepcheck_analyzer | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepCheck/BRepCheck_Analyzer.hxx) | `data/raw/occt-7.9.0/BRepCheck_Analyzer.hxx` | 5 | pending_human_review |
| occt_brepadaptor_surface | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepAdaptor/BRepAdaptor_Surface.hxx) | `data/raw/occt-7.9.0/BRepAdaptor_Surface.hxx` | 14 | pending_human_review |
| occt_brepbuilderapi_makeface | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepBuilderAPI/BRepBuilderAPI_MakeFace.hxx) | `data/raw/occt-7.9.0/BRepBuilderAPI_MakeFace.hxx` | 10 | pending_human_review |
| occt_breplib | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepLib/BRepLib.hxx) | `data/raw/occt-7.9.0/BRepLib.hxx` | 23 | pending_human_review |
| occt_breplib_find_surface | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepLib/BRepLib_FindSurface.hxx) | `data/raw/occt-7.9.0/BRepLib_FindSurface.hxx` | 2 | pending_human_review |
| occt_geomconvert_approx_surface | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/GeomConvert/GeomConvert_ApproxSurface.hxx) | `data/raw/occt-7.9.0/GeomConvert_ApproxSurface.hxx` | 5 | pending_human_review |
| occt_geomplate_build_plate_surface | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/GeomPlate/GeomPlate_BuildPlateSurface.hxx) | `data/raw/occt-7.9.0/GeomPlate_BuildPlateSurface.hxx` | 9 | pending_human_review |
| occt_shapeanalysis_surface | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeAnalysis/ShapeAnalysis_Surface.hxx) | `data/raw/occt-7.9.0/ShapeAnalysis_Surface.hxx` | 16 | pending_human_review |
| occt_shapefix_edge | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Edge.hxx) | `data/raw/occt-7.9.0/ShapeFix_Edge.hxx` | 9 | pending_human_review |
| occt_shapefix_face | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Face.hxx) | `data/raw/occt-7.9.0/ShapeFix_Face.hxx` | 14 | pending_human_review |
| occt_shapefix_shape | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Shape.hxx) | `data/raw/occt-7.9.0/ShapeFix_Shape.hxx` | 2 | pending_human_review |
| occt_shapefix_wire | [OCCT](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Wire.hxx) | `data/raw/occt-7.9.0/ShapeFix_Wire.hxx` | 26 | pending_human_review |

## 2. 概念（34 项）

核对概念含义、别名是否等价；别名若过宽，请删除或缩窄。

| 概念 ID | 名称与别名 | 原文证据 | 人工状态 |
| --- | --- | --- | --- |
| bspline_surface | B-spline surface; BSpline surface, Geom_BSplineSurface | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/Geom/Geom_BSplineSurface.hxx#L46-L59)：A BSpline surface is defined by: | pending_human_review |
| surface_degree | surface degree; degree, degrees | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/Geom/Geom_BSplineSurface.hxx#L46-L59)：its degrees, in the u and v parametric directions | pending_human_review |
| control_pole | control pole; pole, control point | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/Geom/Geom_BSplineSurface.hxx#L60-L95)：the poles table, which is a double array of gp_Pnt points | pending_human_review |
| surface_weight | surface weight; weight, weights | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/Geom/Geom_BSplineSurface.hxx#L60-L95)：the weights table, which is a double array of reals | pending_human_review |
| knot | knot; knots | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/Geom/Geom_BSplineSurface.hxx#L101-L142)：The knots are the parameters of the | pending_human_review |
| knot_multiplicity | knot multiplicity; multiplicity, multiplicities | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/Geom/Geom_BSplineSurface.hxx#L101-L142)：multiplicities define the repetition of the knots. | pending_human_review |
| surface_continuity | surface continuity; continuity, GeomAbs_Shape | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/Geom/Geom_BSplineSurface.hxx#L101-L142)：degree of continuity of the surface at that knot | pending_human_review |
| periodic_surface | periodic surface; periodicity, IsUPeriodic | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/Geom/Geom_Surface.hxx#L160-L167)：Checks if this surface is periodic in the u parametric direction. | pending_human_review |
| closed_surface | closed surface; closure, IsUClosed | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/Geom/Geom_Surface.hxx#L145-L150)：Checks whether this surface is closed in the u parametric direction. | pending_human_review |
| surface_derivative | surface derivative; first derivative, second derivative, D1, D2 | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/Geom/Geom_Surface.hxx#L224-L227)：Computes the point P and the first derivatives | pending_human_review |
| point_approximation | point approximation; GeomAPI_PointsToBSplineSurface, approximation | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/GeomAPI/GeomAPI_PointsToBSplineSurface.hxx#L84-L90)：array of  Points.  The resulting BSpline | pending_human_review |
| point_interpolation | point interpolation; Interpolate, interpolation | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/GeomAPI/GeomAPI_PointsToBSplineSurface.hxx#L167-L171)：Interpolates  a BSpline Surface passing  through  an | pending_human_review |
| fit_tolerance | fitting tolerance; Tol3D, distance tolerance | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/GeomAPI/GeomAPI_PointsToBSplineSurface.hxx#L84-L90)：BSpline will be lower to Tol3D. | pending_human_review |
| face | B-Rep face; TopoDS_Face, face | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRep/BRep_Tool.hxx#L56-L57)：Returns the geometric surface of the face. | pending_human_review |
| edge | B-Rep edge; TopoDS_Edge, edge | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRep/BRep_Tool.hxx#L99-L101)：Returns the 3D curve  of the edge. | pending_human_review |
| pcurve | edge pcurve; PCurve, curve on surface, CurveOnSurface | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRep/BRep_Tool.hxx#L119-L125)：parametric  space of  the | pending_human_review |
| edge_tolerance | edge tolerance; tolerance, edge tolerance | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepCheck/BRepCheck_Analyzer.hxx#L138-L146)：tolerance value coded on the edge. | pending_human_review |
| same_parameter | SameParameter flag; SameParameter | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepCheck/BRepCheck_Analyzer.hxx#L138-L146)：If the edge is contained by a face, and it has SameParameter and | pending_human_review |
| same_range | SameRange flag; SameRange | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepCheck/BRepCheck_Analyzer.hxx#L138-L146)：SameRange flags set to Standard_True, IsValid checks | pending_human_review |
| shape_validity | shape validity; validity, BRepCheck_Analyzer, IsValid | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepCheck/BRepCheck_Analyzer.hxx#L29-L35)：A framework to check the overall | pending_human_review |
| shape_analysis | shape analysis; ShapeAnalysis, diagnosis | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepCheck/BRepCheck_Analyzer.hxx#L29-L35)：ShapeAnalysis, ShapeUpgrade, and ShapeFix packages. | pending_human_review |
| shape_fix | shape repair; ShapeFix, repair | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepCheck/BRepCheck_Analyzer.hxx#L29-L35)：ShapeAnalysis, ShapeUpgrade, and ShapeFix packages. | pending_human_review |
| missing_pcurve | missing pcurve; no pcurve, missing pcurve | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Edge.hxx#L42-L48)：- no 3d curve or pcurve, | pending_human_review |
| missing_curve3d | missing 3D curve; no 3d curve, missing 3d curve | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Edge.hxx#L42-L48)：- no 3d curve or pcurve, | pending_human_review |
| edge_repair | edge repair; ShapeFix_Edge, FixAddPCurve, FixAddCurve3d | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Edge.hxx#L42-L48)：Fixing invalid edge. | pending_human_review |
| face_repair | face repair; ShapeFix_Face | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Face.hxx#L47-L51)：various fixes on face | pending_human_review |
| wire_repair | wire repair; ShapeFix_Wire | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Wire.hxx#L39-L78)：tools for repairing a wire. | pending_human_review |
| wire_gap | wire gap; gap between edges, disconnected edges | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Wire.hxx#L392-L397)：Test if two adjucent edges are disconnected in 2d | pending_human_review |
| self_intersection | self intersection; self-intersecting pcurve, self intersection | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Wire.hxx#L517-L526)：Detect and fix self-intersecting pcurve | pending_human_review |
| surface_singularity | surface singularity; singularity, singularities | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeAnalysis/ShapeAnalysis_Surface.hxx#L33-L57)：detection surface singularities | pending_human_review |
| missing_natural_boundary | missing natural boundary; missing natural boundary, no natural boundary | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Face.hxx#L188-L193)：Adds natural boundary on face if it is missing. | pending_human_review |
| reversed_pcurve | reversed pcurve; opposite pcurve, reversed pcurve | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Edge.hxx#L150-L160)：Fixes edge if pcurve is directed opposite to 3d curve | pending_human_review |
| degenerated_edge | degenerated edge; degenerate edge, degenerated edge | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Wire.hxx#L385-L389)：Fixes Degenerated Edge | pending_human_review |
| null_length_edge | null length edge; zero length edge, null length edge | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Wire.hxx#L336-L342)：Fixes Null Length Edge | pending_human_review |

## 3. 类型化关系（22 条）

核对方向、关系类型和引文是否支持该主张；仅允许一跳，诊断关系不得被当成必然因果。

| 关系 ID | 主张 | 原文证据 | 人工状态 |
| --- | --- | --- | --- |
| rel_001 | shape_validity → diagnosed_with → shape_analysis | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepCheck/BRepCheck_Analyzer.hxx#L29-L35)：diagnose its specific anomalies and correct them using the services of | pending_human_review |
| rel_002 | shape_validity → corrected_with → shape_fix | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepCheck/BRepCheck_Analyzer.hxx#L29-L35)：ShapeAnalysis, ShapeUpgrade, and ShapeFix packages. | pending_human_review |
| rel_003 | same_parameter → checked_by → shape_validity | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepCheck/BRepCheck_Analyzer.hxx#L138-L146)：SameParameter and SameRange flags set to Standard_True | pending_human_review |
| rel_004 | same_range → checked_by → shape_validity | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepCheck/BRepCheck_Analyzer.hxx#L138-L146)：SameRange flags set to Standard_True, IsValid checks | pending_human_review |
| rel_005 | edge_tolerance → checked_by → shape_validity | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepCheck/BRepCheck_Analyzer.hxx#L138-L146)：is less than or equal to tolerance | pending_human_review |
| rel_006 | missing_pcurve → remedied_by → edge_repair | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Edge.hxx#L101-L117)：Adds pcurve(s) of the edge if missing | pending_human_review |
| rel_007 | missing_curve3d → remedied_by → edge_repair | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Edge.hxx#L125-L132)：Tries to build 3d curve of the edge if missing | pending_human_review |
| rel_008 | same_parameter → remedied_by → edge_repair | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Edge.hxx#L165-L197)：Tries to make edge SameParameter | pending_human_review |
| rel_009 | same_range → remedied_by → edge_repair | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Edge.hxx#L165-L197)：First, it makes edge same range if SameRange flag is not set. | pending_human_review |
| rel_010 | wire_gap → remedied_by → wire_repair | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Wire.hxx#L403-L405)：Fixes gap between ends of 3d curves | pending_human_review |
| rel_011 | self_intersection → remedied_by → wire_repair | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Wire.hxx#L517-L526)：Detect and fix self-intersecting pcurve | pending_human_review |
| rel_012 | surface_singularity → diagnosed_with → shape_analysis | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeAnalysis/ShapeAnalysis_Surface.hxx#L33-L57)：detection surface singularities | pending_human_review |
| rel_013 | face → repaired_with → face_repair | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Face.hxx#L47-L51)：various fixes on face | pending_human_review |
| rel_014 | missing_natural_boundary → remedied_by → face_repair | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Face.hxx#L188-L193)：Adds natural boundary on face if it is missing. | pending_human_review |
| rel_015 | reversed_pcurve → remedied_by → edge_repair | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Edge.hxx#L150-L160)：Fixes edge if pcurve is directed opposite to 3d curve | pending_human_review |
| rel_016 | degenerated_edge → remedied_by → wire_repair | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Wire.hxx#L385-L389)：Fixes Degenerated Edge | pending_human_review |
| rel_017 | null_length_edge → remedied_by → wire_repair | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/ShapeFix/ShapeFix_Wire.hxx#L336-L342)：Fixes Null Length Edge | pending_human_review |
| rel_018 | pcurve → representation_of → edge | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRep/BRep_Tool.hxx#L119-L125)：curve  associated to the  edge | pending_human_review |
| rel_019 | knot_multiplicity → determines → surface_continuity | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/Geom/Geom_BSplineSurface.hxx#L101-L142)：Degree of continuity at knot(i) = Degree - Multi(i) | pending_human_review |
| rel_020 | closed_surface → required_for → periodic_surface | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/Geom/Geom_Surface.hxx#L160-L167)：this surface is closed in the u parametric direction, and | pending_human_review |
| rel_021 | surface_continuity → required_for → surface_derivative | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/Geom/Geom_Surface.hxx#L224-L227)：Raised if the continuity of the surface is not C1. | pending_human_review |
| rel_022 | fit_tolerance → constrains → point_approximation | [片段](https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/GeomAPI/GeomAPI_PointsToBSplineSurface.hxx#L84-L90)：BSpline will be lower to Tol3D. | pending_human_review |

## 4. 独立英文测试题草稿（30 题）

五类各六题，均为合成场景；请检查题意、证据需求、答案是否在语料中，以及与十道开发题是否同一家族。测试排序尚未查看。

| 题号 / 家族 | 类别 | 题目 | 预定证据需求 / 独立查找来源 | 人工状态 |
| --- | --- | --- | --- | --- |
| test_en_001 / test_adaptor_restriction | definition_api | How does BRepAdaptor_Surface use a face and what does its Restriction flag change? | Constructor contract for access to face geometry and restriction to face boundaries.；occt_brepadaptor_surface | pending_human_review |
| test_en_002 / test_makeface_hole | definition_api | Which MakeFace operation adds a wire as a hole, and what boundary condition must hold? | BRepBuilderAPI_MakeFace Add(W) contract and its warning about crossing bounds.；occt_brepbuilderapi_makeface | pending_human_review |
| test_en_003 / test_findsurface_edges | definition_api | Which OCCT class finds a supporting surface through a set of edges, and how is success reported? | BRepLib_FindSurface purpose and Found/Surface result contract.；occt_breplib_find_surface | pending_human_review |
| test_en_004 / test_convert_surface | definition_api | Which API approximates an existing surface as a BSpline surface within a tolerance? | GeomConvert_ApproxSurface purpose and tolerance input.；occt_geomconvert_approx_surface | pending_human_review |
| test_en_005 / test_plate_constraints | definition_api | Which API constructs a plate surface from curve or point constraints? | GeomPlate_BuildPlateSurface class purpose and accepted constraints.；occt_geomplate_build_plate_surface | pending_human_review |
| test_en_006 / test_surface_analysis_scope | definition_api | What additional operations does ShapeAnalysis_Surface provide beyond Geom_Surface? | Documented singularity detection, spatial closure and point projection functions.；occt_shapeanalysis_surface | pending_human_review |
| test_en_007 / test_parametric_bounds | representation | How are the U and V bounds of a Geom_Surface obtained, including an unbounded direction? | Geom_Surface Bounds API statement and infinite bound behavior.；occt_geom_surface | pending_human_review |
| test_en_008 / test_control_net_corners | representation | Which poles of a nonperiodic BSpline surface are its four parametric corners? | Exact control net corner indices and nonperiodic qualification.；occt_geom_bspline_surface | pending_human_review |
| test_en_009 / test_knot_storage | representation | How are the two knot sequences of Geom_BSplineSurface organised by parametric direction? | Two increasing sequences without repetition, one per direction.；occt_geom_bspline_surface | pending_human_review |
| test_en_010 / test_adaptor_surface_type | representation | What geometric surface types can BRepAdaptor_Surface report? | GetType API enumeration of supported surface classes.；occt_brepadaptor_surface | pending_human_review |
| test_en_011 / test_face_wire_restriction | representation | How can a wire restrict a face built on a nonplanar surface? | MakeFace surface and wire construction contract, including wire-on-surface condition.；occt_brepbuilderapi_makeface | pending_human_review |
| test_en_012 / test_edge_pcurve_space | representation | What does CurveOnSurface return for an edge in a face, and when may the curve be absent? | BRep_Tool CurveOnSurface contract, parameter range and NULL possibility.；occt_brep_tool | pending_human_review |
| test_en_013 / test_approx_segments | fitting | Which maximum segment and degree parameters constrain GeomConvert_ApproxSurface? | Constructor parameters MaxSegments, MaxDegU and MaxDegV.；occt_geomconvert_approx_surface | pending_human_review |
| test_en_014 / test_plate_initial_surface | fitting | What happens when GeomPlate_BuildPlateSurface has no initial surface loaded? | Initial surface loading and automatic construction behavior.；occt_geomplate_build_plate_surface | pending_human_review |
| test_en_015 / test_plate_angle_tolerance | fitting | Which tolerance controls the largest angle between a plate constraint and target surface? | GeomPlate_BuildPlateSurface TolAng meaning and stated default.；occt_geomplate_build_plate_surface | pending_human_review |
| test_en_016 / test_edge_surface_distance | fitting | How does BRepLib_FindSurface use edge tolerances and report the distance to the found surface? | Null tolerance behavior and Tolerance method result.；occt_breplib_find_surface | pending_human_review |
| test_en_017 / test_surface_approx_error | fitting | Which result reports the greatest distance after GeomConvert_ApproxSurface approximation? | Approximation result and greatest-distance API statement.；occt_geomconvert_approx_surface | pending_human_review |
| test_en_018 / test_plate_constraint_error | fitting | What geometric differences can be evaluated on plate surface constraints after construction? | Distance, angle between normals and curvature evaluation on constraints.；occt_geomplate_build_plate_surface | pending_human_review |
| test_en_019 / test_trim_u_interval | boundary_continuity | How can a BRepAdaptor_Surface be restricted to a U interval? | UTrim contract and resulting trimmed surface.；occt_brepadaptor_surface | pending_human_review |
| test_en_020 / test_trim_v_interval | boundary_continuity | How can a BRepAdaptor_Surface be restricted to a V interval? | VTrim contract and resulting trimmed surface.；occt_brepadaptor_surface | pending_human_review |
| test_en_021 / test_wire_reorder | boundary_continuity | Which ShapeFix_Wire operation reorders edges during repair? | FixReorder API or Perform order showing reordering.；occt_shapefix_wire | pending_human_review |
| test_en_022 / test_wire_closure | boundary_continuity | Which grouped fixes does ShapeFix_Wire apply to close a wire? | FixClosed operation and its connected, degenerated and lacking fixes.；occt_shapefix_wire | pending_human_review |
| test_en_023 / test_seam_pcurves | boundary_continuity | How many pcurves should a seam edge have, and how is their order handled? | Seam edge description with forward and reversed pcurves.；occt_shapefix_wire | pending_human_review |
| test_en_024 / test_face_natural_boundary | boundary_continuity | When can ShapeFix_Face add a missing natural boundary? | FixAddNaturalBound cases and return meaning.；occt_shapefix_face | pending_human_review |
| test_en_025 / test_missing_edge_pcurve | tolerance_validity | Which ShapeFix_Edge procedure adds a missing pcurve by projection? | FixAddPCurve purpose, prerequisites and return status.；occt_shapefix_edge | pending_human_review |
| test_en_026 / test_missing_edge_curve3d | tolerance_validity | Which ShapeFix_Edge procedure rebuilds a missing 3D edge curve? | FixAddCurve3d purpose and success/failure statuses.；occt_shapefix_edge | pending_human_review |
| test_en_027 / test_surface_singularity_precision | tolerance_validity | How does ShapeAnalysis_Surface decide whether a surface singularity counts at a given precision? | HasSingularities definition with singularity size threshold.；occt_shapeanalysis_surface | pending_human_review |
| test_en_028 / test_wire_gap_2d | tolerance_validity | What can ShapeFix_Wire do when adjacent edges are connected in 3D but disconnected in 2D? | FixLacking behavior: vertex tolerance increase or added 2D edge.；occt_shapefix_wire | pending_human_review |
| test_en_029 / test_small_wire_removal | tolerance_validity | How is a small-area wire handled during ShapeFix_Face Perform? | Face fix status or small-area wire handling contract.；occt_shapefix_face | pending_human_review |
| test_en_030 / test_pcurve_self_intersection | tolerance_validity | What repair choices are documented for a self-intersecting edge pcurve? | ShapeFix_Wire repair alternatives and tolerance/geometry conditions.；occt_shapefix_wire | pending_human_review |

## 5. 俄英配对题草稿（10 题）

核对俄文是否表达对应英文题的同一任务，并保留专业术语。自动译文将另行记录。

| 配对 ID | 英文题 ID | 俄文题目 | 人工状态 |
| --- | --- | --- | --- |
| ru_pair_01 | test_en_001 | Как BRepAdaptor_Surface использует грань и что изменяет флаг Restriction? | pending_human_review |
| ru_pair_02 | test_en_004 | Какой API аппроксимирует существующую поверхность B-сплайновой поверхностью с заданным допуском? | pending_human_review |
| ru_pair_03 | test_en_007 | Как получить границы параметров U и V поверхности Geom_Surface, включая неограниченное направление? | pending_human_review |
| ru_pair_04 | test_en_012 | Что возвращает CurveOnSurface для ребра грани и когда такая кривая может отсутствовать? | pending_human_review |
| ru_pair_05 | test_en_014 | Что происходит, если в GeomPlate_BuildPlateSurface не задана исходная поверхность? | pending_human_review |
| ru_pair_06 | test_en_018 | Какие геометрические отклонения можно оценить на ограничениях пластинчатой поверхности после её построения? | pending_human_review |
| ru_pair_07 | test_en_021 | Какая операция ShapeFix_Wire меняет порядок рёбер при исправлении контура? | pending_human_review |
| ru_pair_08 | test_en_023 | Сколько параметрических кривых должно иметь шовное ребро и как учитывается их порядок? | pending_human_review |
| ru_pair_09 | test_en_025 | Какая процедура ShapeFix_Edge добавляет отсутствующую параметрическую кривую проецированием? | pending_human_review |
| ru_pair_10 | test_en_029 | Как ShapeFix_Face обрабатывает контур с малой площадью во время Perform? | pending_human_review |

## 复核记录

- 复核人：
- 复核日期：
- 认可的编号：
- 需要修改或驳回的编号及理由：
- 独立发现的证据片段 ID（可留至标注池阶段）：
