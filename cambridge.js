/* Cambridge IELTS 11–21 section: shared container. Each book lives in cam/<n>.js and pushes itself here.
   Book format (all teaching text, examples, passages, scripts and questions are newly written, not copied from the books):
   {n, vocab:{desc, w:`word|pos|fa|ex|ipa|def|syn|ant|col|fam|forms|reg|unit`, links:`unit|existing word`},
    grammar:[lesson], teach:[lesson], drills:[lesson],
    mocks:[{id,t,L:{parts:[{t,ctx,script:[[speaker,text]],g:[group]}]},R:{parts:[{t,title,text:[..],g:[group]}]},W:{t1,t2},S:{p1,p2,p3}}]}
   lesson = {id,g(group name),t,where,en,fa,ex:[[en,fa]],qi,q:[{q,o?,a,why}]}
   group  = {k:"gap|mc|multi|tf|yn|match", ins, title?, text? (with [[n]] gaps), opts?:[[letter,text]], items:[{n,q?,o?,a,why}]}
   Vocab card ids = n*1e6 + line index: only append lines, never reorder or delete. */
window.ENB_CAM={books:[]};
