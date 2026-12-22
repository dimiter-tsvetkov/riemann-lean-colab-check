import zipfile, re, sys, shutil
from lxml import etree
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
q=lambda t:'{%s}%s'%(W,t)
ORD={
'tblPr':['tblStyle','tblpPr','tblOverlap','bidiVisual','tblStyleRowBandSize','tblStyleColBandSize','tblW','jc','tblCellSpacing','tblInd','tblBorders','shd','tblLayout','tblCellMar','tblLook','tblCaption','tblDescription'],
'pPr':['pStyle','keepNext','keepLines','pageBreakBefore','framePr','widowControl','numPr','suppressLineNumbers','pBdr','shd','tabs','suppressAutoHyphens','kinsoku','wordWrap','overflowPunct','topLinePunct','autoSpaceDE','autoSpaceDN','bidi','adjustRightInd','snapToGrid','spacing','ind','contextualSpacing','mirrorIndents','suppressOverlap','jc','textDirection','textAlignment','textboxTightWrap','outlineLvl','divId','cnfStyle','rPr','sectPr','pPrChange'],
'trPr':['cnfStyle','divId','gridBefore','gridAfter','wBefore','wAfter','cantSplit','trHeight','tblHeader','tblCellSpacing','jc','hidden'],
'tcPr':['cnfStyle','tcW','gridSpan','hMerge','vMerge','tcBorders','shd','noWrap','tcMar','textDirection','tcFitText','vAlign','hideMark'],
'style':['name','aliases','basedOn','next','link','autoRedefine','hidden','uiPriority','semiHidden','unhideWhenUsed','qFormat','locked','personal','personalCompose','personalReply','rsid','pPr','rPr','tblPr','trPr','tcPr','tblStylePr'],
'settings':['writeProtection','view','zoom','removePersonalInformation','removeDateAndTime','doNotDisplayPageBoundaries','displayBackgroundShape','printPostScriptOverText','printFractionalCharacterWidth','printFormsData','embedTrueTypeFonts','embedSystemFonts','saveSubsetFonts','saveFormsData','mirrorMargins','alignBordersAndEdges','bordersDoNotSurroundHeader','bordersDoNotSurroundFooter','gutterAtTop','hideSpellingErrors','hideGrammaticalErrors','activeWritingStyle','proofState','formsDesign','attachedTemplate','linkStyles','stylePaneFormatFilter','stylePaneSortMethod','documentType','mailMerge','revisionView','trackRevisions','doNotTrackMoves','doNotTrackFormatting','documentProtection','autoFormatOverride','styleLockTheme','styleLockQFSet','defaultTabStop','autoHyphenation','consecutiveHyphenLimit','hyphenationZone','doNotHyphenateCaps','showEnvelope','summaryLength','clickAndTypeStyle','defaultTableStyle','evenAndOddHeaders','bookFoldRevPrinting','bookFoldPrinting','bookFoldPrintingSheets','drawingGridHorizontalSpacing','drawingGridVerticalSpacing','displayHorizontalDrawingGridEvery','displayVerticalDrawingGridEvery','doNotUseMarginsForDrawingGridOrigin','drawingGridHorizontalOrigin','drawingGridVerticalOrigin','doNotShadeFormData','noPunctuationKerning','characterSpacingControl','printTwoOnOne','strictFirstAndLastChars','noLineBreaksAfter','noLineBreaksBefore','savePreviewPicture','doNotValidateAgainstSchema','saveInvalidXml','ignoreMixedContent','alwaysShowPlaceholderText','doNotDemarcateInvalidXml','saveXmlDataOnly','useXSLTWhenSaving','saveThroughXslt','showXMLTags','alwaysMergeEmptyNamespace','updateFields','hdrShapeDefaults','footnotePr','endnotePr','compat','docVars','rsids','mathPr','attachedSchema','themeFontLang','clrSchemeMapping','doNotIncludeSubdocsInStats','doNotAutoCompressPictures','forceUpgrade','captions','readModeInkLockDown','smartTagType','schemaLibrary','shapeDefaults','doNotEmbedSmartTags','decimalSymbol','listSeparator'],
}
def reorder(el,order):
    idx={n:i for i,n in enumerate(order)}
    kids=list(el)
    kids.sort(key=lambda c: idx.get(etree.QName(c).localname, 999))
    for c in kids: el.remove(c)
    for c in kids: el.append(c)
src,dst=sys.argv[1],sys.argv[2]
zin=zipfile.ZipFile(src); zout=zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED)
for it in zin.infolist():
    if it.filename.endswith('/'): continue
    data=zin.read(it.filename)
    if it.filename in ('word/document.xml','word/styles.xml','word/settings.xml','word/numbering.xml','word/footer1.xml') or it.filename.startswith('word/footer'):
        root=etree.fromstring(data)
        for el in root.iter():
            if el.tail is not None and el.tail.strip(): el.tail=None
        for name,order in ORD.items():
            for el in root.iter(q(name)): reorder(el,order)
        if it.filename=='word/numbering.xml':
            for n in root.iter(q('nsid')):
                v=n.get(q('val')); n.set(q('val'),(v+'0'*8)[:8])
        data=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
    zout.writestr(it,data)
zout.close()
