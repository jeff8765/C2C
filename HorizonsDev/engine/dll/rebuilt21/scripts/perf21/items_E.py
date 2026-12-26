# -*- coding: ascii -*-
"""Round 21 (performance), items E1 + E2: the property solver (CvPropertySolver::doTurn, every game turn).
Format: engine/r21patch.py.  Switch bits (GC.getHZ_PERF21_OFF(), item A0): 16 = E1 off, 128 = E2 off.
Notes: engine/perf21/notes_E.md.

E1  Target lists of the property propagators without bst::function temporaries.  CvPropertyPropagator::getTargetObjects
    went enumerateRelatedCond -> foreachRelatedCond -> foreachRelated -> foreachNear -> foreachOn -> foreach, passing a
    bst::function BY VALUE at every step; under VC7.1 every bind functor is heap-allocated, so each plot of the 3x3
    rect cost about 2 heap allocations + frees (more with a target condition), for 4 plot->plot and 4 plot->city
    propagators of every one of the 30,832 plots, every turn.  New non-virtual CvPropertyPropagator::hzGetTargetObjects
    handles source PLOT / CITY, target PLOT / CITY, relation NEAR / SAME_PLOT (= every propagator of
    CIV4PropertyInfos.xml) by walking the same rect with the same iterator and pushing the same objects in the same
    order, evaluating the target condition on the same objects in the same order; everything else calls the old
    getTargetObjects.  Two non-virtual helpers on CvGameObjectPlot (they need m_pPlot).  Result-identical.
E2  Allocation reuse inside the solver: VC7.1's vector::clear() frees the storage (it is _Tidy()), so the context
    vectors regrew from nothing every turn (about 28 reallocations, each copying every context with its two heap
    vectors), and the r15 target buffer reallocated for every propagator.  E2 empties them with erase() (keeps the
    capacity), builds each propagator context empty in the vector and fills it in place (the temporary's two vectors
    were copied and freed for every context), and gives hzDoCorrect a reused zero-filled buffer instead of a fresh
    vector (the old one was a copy of cache2, which is never written = always empty, resized = all zeros).
    Same contexts, same order, same values.  Result-identical.
"""

SOLVER_INST = 'void CvPropertySolver::instantiatePropagator('

E1 = ('E1', 'property solver: propagator target lists without bst::function temporaries', [
    dict(file='CvGameObject.h', what='declare the two plot helpers',
         func='class CvGameObjectPlot : public CvGameObject',
         anchor=['virtual void foreachManipulator(ManipCallbackFn func) const;'],
         mode='before',
         text='''\
    // Horizons r21 E1: foreachOn / foreachNear into a vector, with an optional condition, for PLOT and CITY targets
    // only, without bst::function temporaries (same objects, same order as enumerateRelatedCond)
    void hzEnumerateOnCond(std::vector<const CvGameObject*>& kEnum, GameObjectTypes eType, const BoolExpr* pExpr) const;
    void hzEnumerateNearCond(std::vector<const CvGameObject*>& kEnum, GameObjectTypes eType, const BoolExpr* pExpr, int iDistance) const;
'''.rstrip('\n')),
    dict(file='CvGameObject.cpp', what='the two plot helpers',
         anchor=['void CvGameObjectPlot::foreachNear(GameObjectTypes eType, bst::function<void(const CvGameObject*)> func, int iDistance) const'],
         mode='before',
         text='''\
// Horizons r21 E1 (2026-12): the solver's propagator targets.  enumerateRelatedCond(PLOT or CITY, SAME_PLOT / NEAR)
// reaches, per plot, CvGameObjectPlot::foreachOn: PLOT -> func(this); CITY -> foreach -> func(city) if the plot has a
// city; func = callFuncIf (pExpr->evaluate, then addToVector) or addToVector.  These do exactly that, minus the
// heap-allocated bst::function copies.  Only for eType GAMEOBJECT_PLOT / GAMEOBJECT_CITY (the caller checks).
void CvGameObjectPlot::hzEnumerateOnCond(std::vector<const CvGameObject*>& kEnum, GameObjectTypes eType, const BoolExpr* pExpr) const
{
    const CvGameObject* pTarget = NULL;
    if (eType == GAMEOBJECT_PLOT)
    {
        pTarget = this;
    }
    else if (eType == GAMEOBJECT_CITY)
    {
        const CvCity* pCity = m_pPlot->getPlotCity();
        if (pCity)
        {
            pTarget = pCity->getGameObject();
        }
    }
    if (pTarget != NULL && (pExpr == NULL || pExpr->evaluate(pTarget)))
    {
        kEnum.push_back(pTarget);
    }
}

// Horizons r21 E1: the rect walk of foreachNear (same iterator, same order), each plot as in foreachOn
void CvGameObjectPlot::hzEnumerateNearCond(std::vector<const CvGameObject*>& kEnum, GameObjectTypes eType, const BoolExpr* pExpr, int iDistance) const
{
    foreach_(const CvPlot* pPlot, m_pPlot->rect(iDistance, iDistance))
    {
        pPlot->getGameObject()->hzEnumerateOnCond(kEnum, eType, pExpr);
    }
}
'''),
    dict(file='CvPropertyPropagator.h', what='declare hzGetTargetObjects',
         anchor=['void getTargetObjects(const CvGameObject* pObject, std::vector<const CvGameObject*>& apGameObjects) const;'],
         mode='after',
         text='''\
    // Horizons r21 E1: getTargetObjects without bst::function temporaries for the common cases (same result)
    void hzGetTargetObjects(const CvGameObject* pObject, std::vector<const CvGameObject*>& apGameObjects) const;'''),
    dict(file='CvPropertyPropagator.cpp', what='hzGetTargetObjects',
         anchor=['bool CvPropertyPropagator::read(CvXMLLoadUtility *pXML)'],
         mode='before',
         text='''\
// Horizons r21 E1 (2026-12): getTargetObjects for a PLOT or CITY source and PLOT or CITY targets on (SAME_PLOT) or
// around (NEAR) its plot - every propagator of CIV4PropertyInfos.xml.  The old path for these (both source types):
// push the source, then foreachRelated (City / Plot override -> base for NEAR and SAME_PLOT) -> NEAR: foreachNear ->
// getPlot()->foreachNear = rect walk, foreachOn per plot; SAME_PLOT: foreachOn on getPlot().  For a plot source
// getPlot() is the plot itself.  Same objects, same order, same condition evaluations; anything else: the old code.
void CvPropertyPropagator::hzGetTargetObjects(const CvGameObject* pObject, std::vector<const CvGameObject*>& apGameObjects) const
{
    if ((m_eTargetObjectType == GAMEOBJECT_PLOT || m_eTargetObjectType == GAMEOBJECT_CITY)
    && (m_eTargetRelation == RELATION_NEAR || m_eTargetRelation == RELATION_SAME_PLOT))
    {
        const GameObjectTypes eSourceType = pObject->getGameObjectType();
        if (eSourceType == GAMEOBJECT_PLOT || eSourceType == GAMEOBJECT_CITY)
        {
            apGameObjects.push_back(pObject);
            const CvGameObjectPlot* pPlot = pObject->getPlot();
            if (pPlot != NULL)
            {
                if (m_eTargetRelation == RELATION_NEAR)
                {
                    pPlot->hzEnumerateNearCond(apGameObjects, m_eTargetObjectType, m_pExprTargetCondition, m_iTargetRelationData);
                }
                else
                {
                    pPlot->hzEnumerateOnCond(apGameObjects, m_eTargetObjectType, m_pExprTargetCondition);
                }
            }
            return;
        }
    }
    getTargetObjects(pObject, apGameObjects);
}
'''),
    dict(file='CvPropertySolver.cpp', what='instantiatePropagator: use hzGetTargetObjects',
         func=SOLVER_INST,
         anchor=['pPropagator->getTargetObjects(pObject, g_hzPropagatorTargets);'],
         mode='replace',
         text='''\
        if (!(GC.getHZ_PERF21_OFF() & 16))
        {
            // Horizons r21 E1: same targets in the same order, without the bst::function temporaries
            pPropagator->hzGetTargetObjects(pObject, g_hzPropagatorTargets);
        }
        else pPropagator->getTargetObjects(pObject, g_hzPropagatorTargets);'''),
])

E2 = ('E2', 'property solver: keep the storage of its vectors, fill propagator contexts in place', [
    dict(file='CvPropertySolver.h', what='declare PropertyPropagatorContext::hzSetTargets',
         anchor=['void hzDoCorrect(CvPropertySolver* pSolver, std::vector<int>& aiFront, int iCap);'],
         mode='after',
         text='''\
    // Horizons r21 E2: fill a context made from no targets in place (= the 3-argument constructor with apTargets)
    void hzSetTargets(const std::vector<const CvGameObject*>& apTargets);'''),
    dict(file='CvPropertySolver.cpp', what='buffers + hzSetTargets',
         anchor=['void PropertyPropagatorContext::hzDoCorrect(CvPropertySolver* pSolver, std::vector<int>& aiFront, int iCap)'],
         mode='before',
         text='''\
// Horizons r21 E2 (2026-12): reused storage of the solver.  The correct buffer is refilled completely before every
// use, the empty target list is never written - neither can be read stale (a load of another game included).
namespace
{
    std::vector<int> g_hzE2CorrectBuffer;
    const std::vector<const CvGameObject*> g_hzE2NoTargets;
}

// Horizons r21 E2: the body of the 3-argument constructor, on a context constructed with no targets
void PropertyPropagatorContext::hzSetTargets(const std::vector<const CvGameObject*>& apTargets)
{
    const PropertyTypes eProperty = m_pPropagator->getProperty();
    m_apTargetObjects = apTargets;
    m_aiCurrentAmount.reserve(m_apTargetObjects.size());
    foreach_(const CvGameObject* object, m_apTargetObjects)
    {
        m_aiCurrentAmount.push_back(object->getPropertiesConst()->getValueByProperty(eProperty));
    }
}
'''),
    dict(file='CvPropertySolver.cpp', what='hzDoCorrect: reused zero-filled correct buffer',
         func='void PropertyPropagatorContext::hzDoCorrect(',
         anchor=['std::vector<int> aiCorrect = pSolver->getCache2();'],
         mode='before',
         text='''\
    if (!(GC.getHZ_PERF21_OFF() & 128))
    {
        // Horizons r21 E2: cache2 is never written (both readers copy it), so the old aiCorrect below was size()
        // zeros in a fresh heap block; the same zeros in a buffer that keeps its storage
        std::vector<int>& aiHzCorrect = g_hzE2CorrectBuffer;
        aiHzCorrect.assign(m_aiCurrentAmount.size(), 0);
        m_pPropagator->getCorrect(m_aiCurrentAmount, aiFront, aiHzCorrect);
        for (int i = 0; i < (int)aiHzCorrect.size(); i++)
        {
            pSolver->addChange(m_apTargetObjects[i], eProperty, aiHzCorrect[i]);
        }
        return;
    }'''),
    dict(file='CvPropertySolver.cpp', what='instantiatePropagator: keep the target buffer',
         func=SOLVER_INST,
         anchor=['g_hzPropagatorTargets.clear();'],
         mode='replace',
         text='''\
        if (!(GC.getHZ_PERF21_OFF() & 128))
        {
            // Horizons r21 E2: VC7.1's clear() frees the storage; erase keeps it
            g_hzPropagatorTargets.erase(g_hzPropagatorTargets.begin(), g_hzPropagatorTargets.end());
        }
        else g_hzPropagatorTargets.clear();'''),
    dict(file='CvPropertySolver.cpp', what='instantiatePropagator: fill the context in place',
         func=SOLVER_INST,
         anchor=['m_aPropagatorContexts.push_back(PropertyPropagatorContext(pPropagator, pObject, g_hzPropagatorTargets));'],
         mode='replace',
         text='''\
            if (!(GC.getHZ_PERF21_OFF() & 128))
            {
                // Horizons r21 E2: an empty context copies no vectors; filled in place it holds what the
                // 3-argument constructor would have put there
                m_aPropagatorContexts.push_back(PropertyPropagatorContext(pPropagator, pObject, g_hzE2NoTargets));
                m_aPropagatorContexts.back().hzSetTargets(g_hzPropagatorTargets);
            }
            else m_aPropagatorContexts.push_back(PropertyPropagatorContext(pPropagator, pObject, g_hzPropagatorTargets));'''),
    dict(file='CvPropertySolver.cpp', what='gatherAndSolve: keep the propagator contexts\' storage',
         func='void CvPropertySolver::gatherAndSolve()',
         anchor=['m_aPropagatorContexts.clear();'],
         mode='replace',
         text='''\
    if (!(GC.getHZ_PERF21_OFF() & 128))
    {
        // Horizons r21 E2: VC7.1's clear() frees the storage, and the vector regrew (copying every context) each turn
        m_aPropagatorContexts.erase(m_aPropagatorContexts.begin(), m_aPropagatorContexts.end());
    }
    else m_aPropagatorContexts.clear();'''),
    dict(file='CvPropertySolver.cpp', what='gatherAndSolve: keep the interaction contexts\' storage',
         func='void CvPropertySolver::gatherAndSolve()',
         anchor=['m_aInteractionContexts.clear();'],
         mode='replace',
         text='''\
    if (!(GC.getHZ_PERF21_OFF() & 128))
    {
        m_aInteractionContexts.erase(m_aInteractionContexts.begin(), m_aInteractionContexts.end()); // Horizons r21 E2
    }
    else m_aInteractionContexts.clear();'''),
    dict(file='CvPropertySolver.cpp', what='gatherAndSolve: keep the source contexts\' storage',
         func='void CvPropertySolver::gatherAndSolve()',
         anchor=['m_aSourceContexts.clear();'],
         mode='replace',
         text='''\
    if (!(GC.getHZ_PERF21_OFF() & 128))
    {
        m_aSourceContexts.erase(m_aSourceContexts.begin(), m_aSourceContexts.end()); // Horizons r21 E2
    }
    else m_aSourceContexts.clear();'''),
])

ITEMS = [E1, E2]

if __name__ == '__main__':
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import r21patch
    sys.exit(r21patch.apply_items(ITEMS, sys.argv, 'items_E.py'))
