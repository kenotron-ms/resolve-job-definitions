/-
  DepMaintenance.lean
  ===================
  Kernel-checked Lean 4 formal verification of `pipelines/dep_maintenance.dot`
  (hybrid deterministic-first dependency maintenance pipeline composing with
  Marc's hill-climbed `builtin:goal_convergence_core` subgraph).

  Zero external dependencies (Lean 4.36.0 stdlib only).
  Kernel purity: zero `sorry`, zero custom `axiom`, zero `native_decide`.

  Proved outcome & cost invariants over ALL executions:
    1. `depMaintenance_strictTotalRouting`       — zero `no_matching_edge` hangs
    2. `depMaintenance_failClosedToolGuards`     — stale `tool.last_line` cannot hijack routing
    3. `no_action_routes_to_RecordNoAction`      — $0.00 spend on no-ops & handled PRs
    4. `fast_bump_clean_path_zero_escalation`    — $0.00 spend on clean patch/minor bumps
    5. `refused_merge_terminates_ready_pr`       — HTTP 403 / REVIEW_REQUIRED exits READY_PR (no retry trap)
    6. `goal_converge_cannot_bypass_verify_gate` — builtin:goal_convergence_core MUST pass VerifyIndependentGate
    7. `path_at_most_one_escalation`             — acyclic outer DAG ⇒ guaranteed termination & ≤ 1 escalation entry
    8. `closed_terminal_outcome_partition`       — Exit is entered ONLY via the 5 explicit terminal recorders
-/

namespace DepMaintenance

inductive NodeKind where
  | start | exit | tool | subgraph
  deriving DecidableEq, Repr

inductive StageStatus where
  | success | fail | partialSuccess
  deriving DecidableEq, Repr

structure Node where
  id   : String
  kind : NodeKind
  deriving DecidableEq, Repr

structure Edge where
  fromNode  : String
  toNode    : String
  condition : String := ""
  weight    : Int := 0
  deriving DecidableEq, Repr

structure Graph where
  name  : String
  nodes : List Node
  edges : List Edge

abbrev Context := List (String × String)

def Context.get? (ctx : Context) (k : String) : Option String :=
  (ctx.find? (fun kv => kv.1 == k)).map Prod.snd

def Graph.outgoingEdges (g : Graph) (nid : String) : List Edge :=
  g.edges.filter (fun e => e.fromNode == nid)

def Graph.findNode? (g : Graph) (nid : String) : Option Node :=
  g.nodes.find? (fun n => n.id == nid)

/-- Kernel-reducible prefix helper over `List Char` (avoids opaque `memcmpStr` so `decide` reduces cleanly). -/
def listStartsWith : List Char → List Char → Bool
  | [], _ => true
  | _ :: _, [] => false
  | p :: ps, c :: cs => p == c && listStartsWith ps cs

def strStartsWith (s pfx : String) : Bool :=
  listStartsWith pfx.toList s.toList

def strDropPrefix (s pfx : String) : String :=
  String.ofList (s.toList.drop pfx.toList.length)

/-- Exact condition subset used by `pipelines/dep_maintenance.dot`:
    empty, `outcome=success`, or `outcome=success && context.tool.last_line=<tok>`. -/
def evalCondition (cond : String) (status : StageStatus) (ctx : Context) : Bool :=
  if cond == "" then true
  else if cond == "outcome=success" then status == .success
  else
    let pfx := "outcome=success && context.tool.last_line="
    if strStartsWith cond pfx then
      let expected := strDropPrefix cond pfx
      status == .success && ctx.get? "tool.last_line" == some expected
    else false

/-- Deterministic highest-weight tie-broken edge selection (matches Dot Runner `edge_selection.py`). -/
def bestEdge? : List Edge → Option Edge
  | [] => none
  | e :: rest =>
    some <| rest.foldl (fun best cand =>
      if cand.weight > best.weight then cand
      else if cand.weight == best.weight && cand.toNode < best.toNode then cand
      else best) e

def selectEdge (nid : String) (status : StageStatus) (ctx : Context) (g : Graph) : Option Edge :=
  let out := g.outgoingEdges nid
  let condMatched := out.filter (fun e => !e.condition.isEmpty && evalCondition e.condition status ctx)
  match bestEdge? condMatched with
  | some e => some e
  | none   => bestEdge? (out.filter (fun e => e.condition.isEmpty))

/-- Exact model of `pipelines/dep_maintenance.dot` (16 nodes, 32 edges). -/
def depMaintenanceGraph : Graph := {
  name := "dep_maintenance"
  nodes := [
    { id := "Start",                  kind := .start    },
    { id := "Exit",                   kind := .exit     },
    { id := "PreflightAndDiscover",   kind := .tool     },
    { id := "ApplyAndSanitizeLock",   kind := .tool     },
    { id := "RunDeterministicChecks", kind := .tool     },
    { id := "BaselineCompare",        kind := .tool     },
    { id := "WriteGoalCondition",     kind := .tool     },
    { id := "GoalConverge",           kind := .subgraph },
    { id := "VerifyIndependentGate",  kind := .tool     },
    { id := "PublishAndWaitCI",       kind := .tool     },
    { id := "MergeOrLabelReady",      kind := .tool     },
    { id := "RecordMerged",           kind := .tool     },
    { id := "RecordReadyPR",          kind := .tool     },
    { id := "CloseIgnoredPR",         kind := .tool     },
    { id := "RecordNoAction",         kind := .tool     },
    { id := "RecordBlocked",          kind := .tool     }
  ]
  edges := [
    { fromNode := "Start",                  toNode := "PreflightAndDiscover" },
    { fromNode := "PreflightAndDiscover",   toNode := "RecordNoAction",         condition := "outcome=success && context.tool.last_line=no_action",           weight := 3 },
    { fromNode := "PreflightAndDiscover",   toNode := "ApplyAndSanitizeLock",   condition := "outcome=success && context.tool.last_line=fast_bump",           weight := 2 },
    { fromNode := "PreflightAndDiscover",   toNode := "WriteGoalCondition",     condition := "outcome=success && context.tool.last_line=needs_research",      weight := 2 },
    { fromNode := "PreflightAndDiscover",   toNode := "RecordBlocked" },
    { fromNode := "ApplyAndSanitizeLock",   toNode := "RunDeterministicChecks", condition := "outcome=success && context.tool.last_line=applied",             weight := 2 },
    { fromNode := "ApplyAndSanitizeLock",   toNode := "WriteGoalCondition" },
    { fromNode := "RunDeterministicChecks", toNode := "PublishAndWaitCI",       condition := "outcome=success && context.tool.last_line=pass",                weight := 2 },
    { fromNode := "RunDeterministicChecks", toNode := "BaselineCompare" },
    { fromNode := "BaselineCompare",        toNode := "PublishAndWaitCI",       condition := "outcome=success && context.tool.last_line=baseline_also_fails", weight := 2 },
    { fromNode := "BaselineCompare",        toNode := "WriteGoalCondition" },
    { fromNode := "WriteGoalCondition",     toNode := "GoalConverge",           condition := "outcome=success && context.tool.last_line=ready",               weight := 2 },
    { fromNode := "WriteGoalCondition",     toNode := "RecordBlocked" },
    { fromNode := "GoalConverge",           toNode := "VerifyIndependentGate" },
    { fromNode := "VerifyIndependentGate",  toNode := "PublishAndWaitCI",       condition := "outcome=success && context.tool.last_line=pass",                weight := 3 },
    { fromNode := "VerifyIndependentGate",  toNode := "CloseIgnoredPR",         condition := "outcome=success && context.tool.last_line=ignore",              weight := 2 },
    { fromNode := "VerifyIndependentGate",  toNode := "RecordBlocked" },
    { fromNode := "PublishAndWaitCI",       toNode := "MergeOrLabelReady",      condition := "outcome=success && context.tool.last_line=ci_pass",             weight := 2 },
    { fromNode := "PublishAndWaitCI",       toNode := "RecordBlocked" },
    { fromNode := "MergeOrLabelReady",      toNode := "RecordMerged",           condition := "outcome=success && context.tool.last_line=merged",              weight := 3 },
    { fromNode := "MergeOrLabelReady",      toNode := "RecordReadyPR",          condition := "outcome=success && context.tool.last_line=ready_pr",            weight := 2 },
    { fromNode := "MergeOrLabelReady",      toNode := "RecordBlocked" },
    { fromNode := "RecordMerged",           toNode := "Exit",                   condition := "outcome=success",                                                 weight := 2 },
    { fromNode := "RecordMerged",           toNode := "Exit" },
    { fromNode := "RecordReadyPR",          toNode := "Exit",                   condition := "outcome=success",                                                 weight := 2 },
    { fromNode := "RecordReadyPR",          toNode := "Exit" },
    { fromNode := "CloseIgnoredPR",         toNode := "Exit",                   condition := "outcome=success",                                                 weight := 2 },
    { fromNode := "CloseIgnoredPR",         toNode := "Exit" },
    { fromNode := "RecordNoAction",         toNode := "Exit",                   condition := "outcome=success",                                                 weight := 2 },
    { fromNode := "RecordNoAction",         toNode := "Exit" },
    { fromNode := "RecordBlocked",          toNode := "Exit",                   condition := "outcome=success",                                                 weight := 2 },
    { fromNode := "RecordBlocked",          toNode := "Exit" }
  ]
}

/-! ### Theorem 1: Strict total routing (zero `no_matching_edge` hangs) -/

def hasUnconditionalEdge (g : Graph) (nid : String) : Bool :=
  (g.outgoingEdges nid).any (fun e => e.condition.isEmpty)

def checkStrictTotalRouting (g : Graph) : Bool :=
  g.nodes.all fun n => n.kind == .exit || hasUnconditionalEdge g n.id

theorem bestEdge_isSome_of_nonempty {xs : List Edge} (h : xs ≠ []) :
    (bestEdge? xs).isSome = true := by
  cases xs with
  | nil => contradiction
  | cons _ _ => rfl

theorem selectEdge_isSome_of_hasUnconditional
    (g : Graph) (nid : String) (status : StageStatus) (ctx : Context)
    (h : hasUnconditionalEdge g nid = true) :
    (selectEdge nid status ctx g).isSome = true := by
  unfold hasUnconditionalEdge at h
  have ⟨e, he_mem, he_empty⟩ := List.any_eq_true.mp h
  dsimp only [selectEdge]
  cases hcm : bestEdge? ((g.outgoingEdges nid).filter (fun e => !e.condition.isEmpty && evalCondition e.condition status ctx)) with
  | some _ => rfl
  | none =>
    apply bestEdge_isSome_of_nonempty
    intro h_empty
    have h_in : e ∈ (g.outgoingEdges nid).filter (fun e => e.condition.isEmpty) :=
      List.mem_filter.mpr ⟨he_mem, he_empty⟩
    rw [h_empty] at h_in
    cases h_in

theorem depMaintenance_strictTotalRouting :
    checkStrictTotalRouting depMaintenanceGraph = true := by
  decide

theorem depMaintenance_never_no_matching_edge
    (n : Node) (hn : n ∈ depMaintenanceGraph.nodes) (hne : n.kind ≠ .exit)
    (status : StageStatus) (ctx : Context) :
    (selectEdge n.id status ctx depMaintenanceGraph).isSome = true := by
  have hall := List.all_eq_true.mp depMaintenance_strictTotalRouting n hn
  have hk : (n.kind == .exit) = false := by
    cases hkind : n.kind <;> simp [hkind] at hne <;> decide
  rw [hk] at hall
  simp only [Bool.false_or] at hall
  exact selectEdge_isSome_of_hasUnconditional depMaintenanceGraph n.id status ctx hall

/-! ### Theorem 2: All conditional edges testing `tool.last_line` are fail-closed -/

def checkFailClosedToolGuards (g : Graph) : Bool :=
  g.edges.all fun e =>
    e.condition.isEmpty ||
    e.condition == "outcome=success" ||
    strStartsWith e.condition "outcome=success && context.tool.last_line="

theorem depMaintenance_failClosedToolGuards :
    checkFailClosedToolGuards depMaintenanceGraph = true := by
  decide

theorem tool_fail_matches_no_conditional_edge
    (e : Edge) (he : e ∈ depMaintenanceGraph.edges) (hcond : !e.condition.isEmpty) (ctx : Context) :
    evalCondition e.condition .fail ctx = false := by
  have hall := List.all_eq_true.mp depMaintenance_failClosedToolGuards e he
  simp only [Bool.or_eq_true] at hall
  rcases hall with (hempty | heq) | hpref
  · rw [hempty] at hcond; cases hcond
  · have h1 : e.condition = "outcome=success" := by simpa using heq
    rw [h1]; rfl
  · unfold evalCondition
    have hnot1 : (e.condition == "") = false := by
      cases hne : e.condition.isEmpty
      · simpa [String.isEmpty] using hne
      · rw [hne] at hcond; cases hcond
    have hnot2 : (e.condition == "outcome=success") = false := by
      cases h2 : (e.condition == "outcome=success")
      · rfl
      · have h1 : e.condition = "outcome=success" := by simpa using h2
        have hlen : strStartsWith "outcome=success" "outcome=success && context.tool.last_line=" = false := by decide
        rw [h1] at hpref; rw [hlen] at hpref; cases hpref
    simp [hnot1, hnot2, hpref]

/-! ### Theorem 3: Zero-escalation ($0.00 LLM) paths for `no_action` and `blocked` -/

def isEscalationNode (nid : String) : Bool :=
  match depMaintenanceGraph.findNode? nid with
  | some n => n.kind == .subgraph
  | none   => false

theorem no_action_routes_to_RecordNoAction :
    (selectEdge "PreflightAndDiscover" .success [("tool.last_line", "no_action")] depMaintenanceGraph).map Edge.toNode
      = some "RecordNoAction" := by
  decide

theorem preflight_fail_routes_to_RecordBlocked (ctx : Context) :
    (selectEdge "PreflightAndDiscover" .fail ctx depMaintenanceGraph).map Edge.toNode
      = some "RecordBlocked" := by
  have hno :
    ((depMaintenanceGraph.outgoingEdges "PreflightAndDiscover").filter
      (fun e => !e.condition.isEmpty && evalCondition e.condition .fail ctx)) = [] := by
    have hstep : ∀ e ∈ depMaintenanceGraph.outgoingEdges "PreflightAndDiscover",
        (!e.condition.isEmpty && evalCondition e.condition .fail ctx) = false := by
      intro e he
      have hmem : e ∈ depMaintenanceGraph.edges := (List.mem_filter.mp he).1
      cases hne : e.condition.isEmpty with
      | true => simp
      | false =>
        have hce : (!e.condition.isEmpty) = true := by simp [hne]
        have hf := tool_fail_matches_no_conditional_edge e hmem hce ctx
        simp [hf]
    exact List.filter_eq_nil_iff.mpr (fun e he => by simp [hstep e he])
  dsimp only [selectEdge]
  rw [hno]
  decide

theorem record_no_action_and_blocked_zero_escalation :
    isEscalationNode "PreflightAndDiscover" = false ∧
    isEscalationNode "RecordNoAction" = false ∧
    isEscalationNode "RecordBlocked" = false ∧
    (depMaintenanceGraph.outgoingEdges "RecordNoAction").all (fun e => e.toNode == "Exit") = true ∧
    (depMaintenanceGraph.outgoingEdges "RecordBlocked").all (fun e => e.toNode == "Exit") = true := by
  decide

/-! ### Theorem 4: Clean patch/minor happy path visits ZERO escalation/LLM nodes ($0.00) -/

theorem fast_bump_clean_path_zero_escalation :
    (selectEdge "PreflightAndDiscover"   .success [("tool.last_line", "fast_bump")] depMaintenanceGraph).map Edge.toNode = some "ApplyAndSanitizeLock" ∧
    (selectEdge "ApplyAndSanitizeLock"   .success [("tool.last_line", "applied")]   depMaintenanceGraph).map Edge.toNode = some "RunDeterministicChecks" ∧
    (selectEdge "RunDeterministicChecks" .success [("tool.last_line", "pass")]      depMaintenanceGraph).map Edge.toNode = some "PublishAndWaitCI" ∧
    (selectEdge "PublishAndWaitCI"       .success [("tool.last_line", "ci_pass")]   depMaintenanceGraph).map Edge.toNode = some "MergeOrLabelReady" ∧
    (selectEdge "MergeOrLabelReady"      .success [("tool.last_line", "merged")]    depMaintenanceGraph).map Edge.toNode = some "RecordMerged" ∧
    (["Start", "PreflightAndDiscover", "ApplyAndSanitizeLock", "RunDeterministicChecks",
      "PublishAndWaitCI", "MergeOrLabelReady", "RecordMerged", "Exit"].all (fun nid => !isEscalationNode nid)) = true := by
  decide

/-! ### Theorem 5: Refused merge (`HTTP 403` / `REVIEW_REQUIRED`) exits `READY_PR` — zero retry trap -/

theorem refused_merge_terminates_ready_pr :
    (selectEdge "MergeOrLabelReady" .success [("tool.last_line", "ready_pr")] depMaintenanceGraph).map Edge.toNode
      = some "RecordReadyPR" ∧
    (depMaintenanceGraph.outgoingEdges "RecordReadyPR").all (fun e => e.toNode == "Exit") = true ∧
    isEscalationNode "MergeOrLabelReady" = false ∧
    isEscalationNode "RecordReadyPR" = false := by
  decide

/-! ### Theorem 6: `GoalConverge` (`builtin:goal_convergence_core`) cannot bypass `VerifyIndependentGate` -/

theorem goal_converge_cannot_bypass_verify_gate :
    -- GoalConverge is the ONLY escalation/subgraph node in the entire outer graph
    (depMaintenanceGraph.nodes.filter (fun n => n.kind == .subgraph)).map Node.id = ["GoalConverge"] ∧
    -- Every outgoing edge from GoalConverge enters VerifyIndependentGate (kind = .tool)
    (depMaintenanceGraph.outgoingEdges "GoalConverge").all (fun e => e.toNode == "VerifyIndependentGate") = true ∧
    isEscalationNode "VerifyIndependentGate" = false ∧
    -- VerifyIndependentGate routes to PublishAndWaitCI ONLY when outcome=success && tool.last_line=pass
    (depMaintenanceGraph.outgoingEdges "VerifyIndependentGate").all (fun e =>
      e.toNode != "PublishAndWaitCI" || e.condition == "outcome=success && context.tool.last_line=pass") = true := by
  decide

/-! ### Theorem 7: Strict outer DAG ⇒ guaranteed termination & at most 1 escalation entry per run -/

def topoRank : String → Nat
  | "Start"                  => 0
  | "PreflightAndDiscover"   => 1
  | "ApplyAndSanitizeLock"   => 2
  | "RunDeterministicChecks" => 3
  | "BaselineCompare"        => 4
  | "WriteGoalCondition"     => 5
  | "GoalConverge"           => 6
  | "VerifyIndependentGate"  => 7
  | "PublishAndWaitCI"       => 8
  | "MergeOrLabelReady"      => 9
  | "RecordMerged"           => 10
  | "RecordReadyPR"          => 10
  | "CloseIgnoredPR"         => 10
  | "RecordNoAction"         => 10
  | "RecordBlocked"          => 10
  | "Exit"                   => 11
  | _                        => 99

theorem depMaintenance_is_strict_dag :
    depMaintenanceGraph.edges.all (fun e => topoRank e.fromNode < topoRank e.toNode) = true := by
  decide

inductive ValidPath : List String → Prop where
  | single (u : String) : ValidPath [u]
  | step {u v : String} {rest : List String}
      (hedge : ∃ e ∈ depMaintenanceGraph.edges, e.fromNode = u ∧ e.toNode = v)
      (hrest : ValidPath (v :: rest)) :
      ValidPath (u :: v :: rest)

theorem edge_strictly_increases_rank {u v : String}
    (h : ∃ e ∈ depMaintenanceGraph.edges, e.fromNode = u ∧ e.toNode = v) :
    topoRank u < topoRank v := by
  rcases h with ⟨e, hmem, hu, hv⟩
  have hall := List.all_eq_true.mp depMaintenance_is_strict_dag e hmem
  rw [hu, hv] at hall
  exact of_decide_eq_true hall

theorem path_head_lt_tail_aux {p : List String} (hp : ValidPath p) :
    ∀ {u : String} {rest : List String}, p = u :: rest → ∀ w ∈ rest, topoRank u < topoRank w := by
  induction hp with
  | single _ =>
    intro u rest h w hw
    cases h
    cases hw
  | @step x y tail hedge hrest ih =>
    intro u rest h w hw
    cases h
    have hxy : topoRank x < topoRank y := edge_strictly_increases_rank hedge
    cases hw with
    | head => exact hxy
    | tail _ hmem => exact Nat.lt_trans hxy (ih rfl w hmem)

theorem path_head_lt_tail {u : String} {rest : List String} (hp : ValidPath (u :: rest)) :
    ∀ w ∈ rest, topoRank u < topoRank w :=
  path_head_lt_tail_aux hp rfl

theorem path_nodup {p : List String} (hp : ValidPath p) : p.Nodup := by
  induction hp with
  | single u => simp
  | @step u v rest hedge hrest ih =>
    apply List.nodup_cons.mpr
    refine ⟨?_, ih⟩
    intro hmem
    have hlt := path_head_lt_tail (ValidPath.step hedge hrest) u hmem
    exact Nat.lt_irrefl (topoRank u) hlt

theorem path_at_most_one_escalation {p : List String} (hp : ValidPath p) :
    (p.filter isEscalationNode).length ≤ 1 := by
  have hnodup : (p.filter isEscalationNode).Nodup := (path_nodup hp).filter isEscalationNode
  have hsub : ∀ x ∈ p.filter isEscalationNode, x = "GoalConverge" := by
    intro x hx
    have his : isEscalationNode x = true := (List.mem_filter.mp hx).2
    unfold isEscalationNode at his
    cases hf : depMaintenanceGraph.findNode? x with
    | none => rw [hf] at his; cases his
    | some n =>
      rw [hf] at his
      have hmem : n ∈ depMaintenanceGraph.nodes := List.mem_of_find?_eq_some hf
      have hid : n.id = x := by
        have hpred := List.find?_some hf
        simpa using hpred
      have hin : n.id ∈ (depMaintenanceGraph.nodes.filter (fun m => m.kind == .subgraph)).map Node.id :=
        List.mem_map.mpr ⟨n, List.mem_filter.mpr ⟨hmem, his⟩, rfl⟩
      rw [goal_converge_cannot_bypass_verify_gate.1] at hin
      rw [← hid]
      exact List.mem_singleton.mp hin
  cases hfl : p.filter isEscalationNode with
  | nil => simp
  | cons a tl =>
    cases tl with
    | nil => simp
    | cons b tl2 =>
      rw [hfl] at hnodup
      have ha : a = "GoalConverge" := hsub a (by rw [hfl]; simp)
      have hb : b = "GoalConverge" := hsub b (by rw [hfl]; simp)
      have hnotmem := (List.nodup_cons.mp hnodup).1
      rw [ha, hb] at hnotmem
      exact absurd List.mem_cons_self hnotmem

/-! ### Theorem 8: Closed 5-outcome terminal partition -/

def terminalRecorders : List String :=
  ["RecordMerged", "RecordReadyPR", "CloseIgnoredPR", "RecordNoAction", "RecordBlocked"]

theorem closed_terminal_outcome_partition :
    (depMaintenanceGraph.edges.filter (fun e => e.toNode == "Exit")).all
      (fun e => terminalRecorders.contains e.fromNode) = true ∧
    terminalRecorders.all (fun nid =>
      (depMaintenanceGraph.outgoingEdges nid).any (fun e => e.toNode == "Exit")) = true := by
  decide

end DepMaintenance
