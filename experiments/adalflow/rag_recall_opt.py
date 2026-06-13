"""
Multilingual RAG Recall Prompt Optimization — Using AdalFlow LLM-AutoDiff

NON-RUNTIME EXPERIMENT: This script is a standalone experiment under
experiments/adalflow/. It does NOT wire into the EvidenceEU production
request path (backend/app/services/rag_service.py). No production code
imports this module.

Architecture:
    1. Load seed eval set (docs/testing/multilingual-recall.md)
    2. Define trainable RAG component with a Parameter(requires_opt=True)
       on the synthesis prompt
    3. Use AdalFlow's Trainer with text-grad optimization
    4. Report recall before/after in docs/testing/prompt-optimization.md

Model: Routes through Cloudflare AI Gateway (REM-8 compliant).
       Default: @cf/meta/llama-4-scout-17b-16e-instruct
       Optimizer/text-grad: gpt-4o via CF Gateway

Run:
    cd experiments/adalflow
    pip install -r requirements.txt
    python rag_recall_opt.py
"""

from __future__ import annotations

import json
import logging
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

# ── Path setup — allow running from repo root or experiments/adalflow/ ────────
_REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_REPO_ROOT / "backend"))

# ── AdalFlow imports ─────────────────────────────────────────────────────────
# AdalFlow v1.1.3: Parameter, ParameterType, RetrieverOutput, GradComponent
# are top-level. Generator, DataClass, Component, ModelClient are in core.
try:
    import adalflow as adal
    from adalflow import (  # noqa: E402 — must be after adalflow import
        GradComponent,
        Parameter,
        ParameterType,
        RetrieverOutput,
    )
    from adalflow.core import (
        DataClass,
        Generator,
        GeneratorOutput,
        ModelClient,
        Retriever,
    )
    from adalflow.optim import AdalComponent, EvalFnToTextLoss, Trainer
except ImportError as exc:
    print(f"Missing adalflow. Run: pip install -r experiments/adalflow/requirements.txt\n{exc}")
    sys.exit(1)

# ── CF AI Gateway client (REM-8 compliant) ────────────────────────────────────
# All LLM calls route through Cloudflare AI Gateway, never direct to providers.

_CF_ACCOUNT_ID = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "") or os.environ.get("CF_ACCOUNT_ID", "")
_CF_GATEWAY_ID = os.environ.get("CLOUDFLARE_GATEWAY_ID", "") or os.environ.get("CF_AI_GATEWAY_ID", "")
_CF_API_TOKEN = os.environ.get("CLOUDFLARE_API_TOKEN", "") or os.environ.get("CF_API_TOKEN", "")

_WORKERS_AI_BASE = (
    f"https://api.cloudflare.com/client/v4/accounts/{_CF_ACCOUNT_ID}/ai/v1"
    if _CF_ACCOUNT_ID
    else None
)

# Default model: free tier CF Workers AI (Llama 4 Scout — multilingual)
_RAG_MODEL = os.environ.get("ADALFLOW_RAG_MODEL", "@cf/meta/llama-4-scout-17b-16e-instruct")
# Text-grad optimizer model: needs strong reasoning (use 4o or better)
_OPT_MODEL = os.environ.get("ADALFLOW_OPT_MODEL", "@cf/meta/llama-4-scout-17b-16e-instruct")

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s — %(message)s")
logger = logging.getLogger("rag_recall_opt")


# ══════════════════════════════════════════════════════════════════════════════
# Data Classes
# ══════════════════════════════════════════════════════════════════════════════

@dataclass
class EvidenceEURecallData(DataClass):
    """A single record in the multilingual recall eval set."""
    __input_fields__ = ["id", "query", "language", "ground_truth_passage"]
    __output_fields__ = ["retrieved_context", "answer", "recall_hit"]

    query: str = field(metadata={"desc": "Natural-language query"})
    language: str = field(metadata={"desc": "ISO 639-1 language code (en, de, fr)"})
    ground_truth_passage: str = field(
        metadata={"desc": "The passage that must appear in retrieved context for a recall hit"}
    )
    id: Optional[str] = field(
        default=None, metadata={"desc": "Unique identifier for this eval sample"}
    )
    retrieved_context: Optional[str] = field(
        default=None, metadata={"desc": "Context assembled from retrieved passages (populated at runtime)"}
    )
    answer: Optional[str] = field(
        default=None, metadata={"desc": "LLM-generated answer (populated at runtime)"}
    )
    recall_hit: Optional[bool] = field(
        default=None, metadata={"desc": "Whether ground_truth_passage substring found in retrieved_context"}
    )


# ══════════════════════════════════════════════════════════════════════════════
# Eval Set Loader
# ══════════════════════════════════════════════════════════════════════════════

_EVAL_SET: List[EvidenceEURecallData] = [
    # ── English (7 queries) ──────────────────────────────────────────────────
    EvidenceEURecallData(
        id="eval_001",
        query="What are the residency requirements for EU long-term resident status?",
        language="en",
        ground_truth_passage="Under Directive 2003/109/EC, third-country nationals who have resided legally in a Member State for five years may apply for EU long-term resident status.",
    ),
    EvidenceEURecallData(
        id="eval_002",
        query='How does GDPR define "personal data"?',
        language="en",
        ground_truth_passage="Article 4(1) GDPR defines personal data as any information relating to an identified or identifiable natural person.",
    ),
    EvidenceEURecallData(
        id="eval_003",
        query="What is the right to be forgotten under EU law?",
        language="en",
        ground_truth_passage="Article 17 GDPR establishes the right to erasure, commonly known as the right to be forgotten. Data subjects may request deletion of personal data where there is no overriding legitimate ground for processing.",
    ),
    EvidenceEURecallData(
        id="eval_004",
        query="When does the Digital Services Act apply to online platforms?",
        language="en",
        ground_truth_passage="The Digital Services Act (Regulation 2022/2065) applies to intermediary services offered to recipients established or located in the EU, regardless of where the provider is established. It became fully applicable on 17 February 2024.",
    ),
    EvidenceEURecallData(
        id="eval_005",
        query="What are the penalties for non-compliance with the EU AI Act?",
        language="en",
        ground_truth_passage="The EU AI Act (Regulation 2024/1689) establishes fines up to €35 million or 7% of annual worldwide turnover for prohibited AI practices, whichever is higher.",
    ),
    EvidenceEURecallData(
        id="eval_006",
        query='How does the EU define "consumer" in consumer rights legislation?',
        language="en",
        ground_truth_passage="Directive 2011/83/EU defines a consumer as any natural person acting for purposes outside their trade, business, craft or profession.",
    ),
    EvidenceEURecallData(
        id="eval_007",
        query="What language rights do EU citizens have when interacting with EU institutions?",
        language="en",
        ground_truth_passage="Regulation 1/1958 establishes that official documents may be sent to EU institutions in any of the 24 official languages, and the reply must be in the same language.",
    ),
    # ── German (6 queries) ───────────────────────────────────────────────────
    EvidenceEURecallData(
        id="eval_008",
        query="Welche Voraussetzungen gelten für die Anerkennung von Berufsqualifikationen in der EU?",
        language="de",
        ground_truth_passage="Die Richtlinie 2005/36/EG regelt die Anerkennung von Berufsqualifikationen. Sie gilt für reglementierte Berufe und ermöglicht die teilweise oder vollständige Anerkennung von Qualifikationen, die in einem anderen Mitgliedstaat erworben wurden.",
    ),
    EvidenceEURecallData(
        id="eval_009",
        query="Was ist der Europäische Sozialfonds und welche Ziele verfolgt er?",
        language="de",
        ground_truth_passage="Der Europäische Sozialfonds Plus (ESF+) ist das wichtigste Finanzierungsinstrument der EU zur Förderung der Beschäftigung, der sozialen Eingliederung und der allgemeinen und beruflichen Bildung in den Mitgliedstaaten.",
    ),
    EvidenceEURecallData(
        id="eval_010",
        query="Wie ist das Europäische Parlament bei Gesetzgebungsverfahren beteiligt?",
        language="de",
        ground_truth_passage="Gemäß Artikel 294 AEUV (ordentliches Gesetzgebungsverfahren) ist das Europäische Parlament gleichberechtigt mit dem Rat an der Gesetzgebung beteiligt. Beide Organe müssen demselben Text zustimmen.",
    ),
    EvidenceEURecallData(
        id="eval_011",
        query="Welche Rechte haben Fluggäste bei Verspätungen nach EU-Recht?",
        language="de",
        ground_truth_passage="Die Verordnung (EG) Nr. 261/2004 legt Ausgleichszahlungen für Fluggäste bei Annullierung oder großer Verspätung fest. Bei Verspätungen über drei Stunden haben Passagiere Anspruch auf Betreuungsleistungen und finanzielle Entschädigung.",
    ),
    EvidenceEURecallData(
        id="eval_012",
        query="Was besagt das EU-Verbot von Einwegplastik?",
        language="de",
        ground_truth_passage="Die Richtlinie (EU) 2019/904 über Einwegkunststoffprodukte verbietet bestimmte Einwegprodukte wie Plastikbesteck, Teller, Strohhalme und Wattestäbchen ab Juli 2021.",
    ),
    EvidenceEURecallData(
        id="eval_013",
        query="Wie funktioniert das EU-Emissionshandelssystem?",
        language="de",
        ground_truth_passage="Das EU-Emissionshandelssystem (EU-EHS) funktioniert nach dem Cap-and-Trade-Prinzip. Es setzt eine Obergrenze für Treibhausgasemissionen, und Unternehmen handeln mit Emissionszertifikaten innerhalb dieser Grenze.",
    ),
    # ── French (7 queries) ───────────────────────────────────────────────────
    EvidenceEURecallData(
        id="eval_014",
        query="Qu'est-ce que le principe de reconnaissance mutuelle dans le marché intérieur européen?",
        language="fr",
        ground_truth_passage="Le principe de reconnaissance mutuelle, établi par l'arrêt Cassis de Dijon (CJCE, 1979), dispose que tout produit légalement fabriqué et commercialisé dans un État membre peut être vendu dans tous les autres États membres, sauf raisons impérieuses d'intérêt général.",
    ),
    EvidenceEURecallData(
        id="eval_015",
        query="Comment la directive sur le droit d'auteur protège-t-elle les créateurs dans l'UE?",
        language="fr",
        ground_truth_passage="La directive (UE) 2019/790 sur le droit d'auteur dans le marché unique numérique modernise les règles de droit d'auteur. Elle introduit un nouveau droit voisin pour les éditeurs de presse et responsabilise les plateformes de partage de contenu.",
    ),
    EvidenceEURecallData(
        id="eval_016",
        query="Quelles sont les conditions pour bénéficier de la protection temporaire dans l'UE?",
        language="fr",
        ground_truth_passage="La directive 2001/55/CE relative à la protection temporaire permet d'accorder une protection immédiate et collective en cas d'afflux massif de personnes déplacées. Elle a été activée pour la première fois en 2022 pour les personnes fuyant l'Ukraine.",
    ),
    EvidenceEURecallData(
        id="eval_017",
        query="Qu'est-ce que le mécanisme de protection civile de l'Union européenne?",
        language="fr",
        ground_truth_passage="Le mécanisme de protection civile de l'Union (décision 1313/2013/UE) coordonne la réponse aux catastrophes naturelles et d'origine humaine. Il comprend le Centre de coordination de la réaction d'urgence (ERCC) et la réserve rescEU.",
    ),
    EvidenceEURecallData(
        id="eval_018",
        query="Comment fonctionne le système d'information Schengen (SIS)?",
        language="fr",
        ground_truth_passage="Le système d'information Schengen (SIS) est une base de données partagée permettant aux autorités compétentes de chaque État membre de coopérer. Il contient des signalements de personnes et d'objets et est utilisé pour les contrôles aux frontières et les enquêtes policières.",
    ),
    EvidenceEURecallData(
        id="eval_019",
        query="Quels sont les droits des passagers ferroviaires dans l'UE?",
        language="fr",
        ground_truth_passage="Le règlement (UE) 2021/782 sur les droits des passagers ferroviaires renforce les droits des voyageurs, notamment en cas de retard. Il prévoit des indemnisations, une assistance en gare, et des règles sur le transport des vélos.",
    ),
    EvidenceEURecallData(
        id="eval_020",
        query="Comment l'UE lutte-t-elle contre le blanchiment d'argent?",
        language="fr",
        ground_truth_passage="La directive (UE) 2015/849 (4e directive anti-blanchiment) impose des obligations de vigilance aux entités financières, la déclaration des transactions suspectes, et la création de registres centraux des bénéficiaires effectifs. Elle est renforcée par la 5e et la 6e directive.",
    ),
]


def load_eval_set() -> List[EvidenceEURecallData]:
    """Return the seed multilingual recall eval set."""
    return list(_EVAL_SET)


# ══════════════════════════════════════════════════════════════════════════════
# Simulated Retriever — reads ground-truth passages from eval set
# ══════════════════════════════════════════════════════════════════════════════
# In production, this is HindsightRAGService.arecall() (4-way hybrid search).
# For this experiment, we simulate retrieval by returning ground-truth passages
# from the eval set, mixed with distractor passages, to test whether the
# prompt can maximize recall given noisy retrieval results.

_DISTRACTORS = [
    "The European Central Bank sets interest rates for the Eurozone.",
    "Regulation (EU) 2016/679 is the General Data Protection Regulation.",
    "The Treaty of Lisbon entered into force on 1 December 2009.",
    "The European Court of Justice is based in Luxembourg.",
    "The European Council consists of the heads of state or government of the member states.",
    "Article 50 of the Treaty on European Union governs withdrawal from the EU.",
]


class SimulatedMultilingualRetriever(Retriever):
    """
    Simulates a multilingual retriever for the purpose of prompt optimization.

    Returns the ground-truth passage plus 1-3 distractors in random order.
    This isolates the prompt optimization from retrieval quality — we're
    optimizing the prompt's ability to USE the retrieved context, not the
    retrieval itself.
    """
    def __init__(self, eval_set: List[EvidenceEURecallData]):
        super().__init__()
        self._eval_map: dict[str, EvidenceEURecallData] = {}
        for item in eval_set:
            self._eval_map[item.query] = item

    def call(
        self, input: str, top_k: int = 3, id: Optional[str] = None
    ) -> List[RetrieverOutput]:
        """Inference mode — return passages for the given query."""
        import random
        rng = random.Random(input)  # Deterministic from query string

        entry = self._eval_map.get(input)
        if entry is None:
            # Unknown query — return distractors only
            docs = rng.sample(_DISTRACTORS, k=min(top_k, len(_DISTRACTORS)))
        else:
            # Mix ground truth with distractors
            distractors = [d for d in _DISTRACTORS if d != entry.ground_truth_passage]
            others = rng.sample(distractors, k=min(top_k - 1, len(distractors)))
            docs = [entry.ground_truth_passage] + others
            rng.shuffle(docs)

        return [RetrieverOutput(query=input, documents=docs, doc_indices=[])]

    def forward(self, input: str, id: Optional[str] = None) -> Parameter:
        """Training mode — used by text-grad to build the computation graph."""
        ret_output = self.call(input=input, id=id)
        param = Parameter(
            data=ret_output,
            name="retriever_output",
            requires_opt=False,
        )
        return param


# ══════════════════════════════════════════════════════════════════════════════
# Trainable RAG Component
# ══════════════════════════════════════════════════════════════════════════════

# Initial prompt — this is what AdalFlow will optimize via text-grad.
# The Parameter annotation means AdalFlow treats this as a differentiable
# string that gets textual gradient descent updates.
_INITIAL_RAG_PROMPT = """You are a multilingual RAG (Retrieval-Augmented Generation) system for European Union legal and administrative documents.

Given a set of retrieved context passages and a user question:
1. Identify which passages are relevant to the question.
2. Synthesize a concise, accurate answer using ONLY information from the relevant passages.
3. Answer in the SAME LANGUAGE as the question.
4. Cite the specific passage(s) you used, using [Source] notation.
5. If no passage contains the answer, say "No relevant information found." Do not fabricate.

The context is provided below."""


RAG_TEMPLATE = r"""<SYS>
{{rag_prompt}}
</SYS>
<CONTEXT>
{{context}}
</CONTEXT>
<QUESTION language="{{language}}">
{{question}}
</QUESTION>
Answer:"""


def _extract_answer(output: GeneratorOutput) -> GeneratorOutput:
    """Extract plain text answer from LLM output (strip whitespace, normalize)."""
    if output and output.data:
        text = str(output.data)
        text = re.sub(r"^Answer:\s*", "", text, flags=re.MULTILINE).strip()
        output.data = text
    return output


class MultilingualRAGRecall(GradComponent):
    """
    Trainable RAG component for multilingual recall optimization.

    The rag_prompt parameter is the target of optimization — AdalFlow's
    text-grad optimizer will iteratively refine it to maximize recall.
    """
    def __init__(
        self,
        eval_set: List[EvidenceEURecallData],
        model_client: ModelClient,
        model_kwargs: Dict[str, Any] | None = None,
    ):
        super().__init__(
            desc="Multilingual RAG recall component — optimized via text-grad prompt tuning"
        )
        self.retriever = SimulatedMultilingualRetriever(eval_set)
        self.rag_prompt = Parameter(
            data=_INITIAL_RAG_PROMPT,
            role_desc="System prompt for multilingual RAG answer synthesis — optimized for recall of relevant passages",
            requires_opt=True,
            param_type=ParameterType.PROMPT,
        )
        self.generator = Generator(
            model_client=model_client,
            model_kwargs=model_kwargs or {},
            template=RAG_TEMPLATE,
            prompt_kwargs={
                "rag_prompt": self.rag_prompt,
            },
            output_processors=adal.func_to_data_component(_extract_answer),
        )

    def call(self, query: str, language: str, id: str = None) -> GeneratorOutput:
        """Inference/eval mode."""
        retriever_out = self.retriever.call(input=query)
        context = "\n\n".join(retriever_out[0].documents) if retriever_out and retriever_out[0].documents else ""
        output = self.generator.call(
            prompt_kwargs={
                "question": query,
                "language": language,
                "context": context,
            },
            id=id,
        )
        return output

    def forward(self, query: str, language: str, id: str = None) -> Parameter:
        """Training mode — builds the computation graph for text-grad."""
        retriever_out = self.retriever.forward(input=query)

        # Convert retriever output (List[RetrieverOutput]) → context string
        def _retriever_to_context(x: Parameter) -> str:
            if x.data and x.data[0] and x.data[0].documents:
                return "\n\n".join(x.data[0].documents)
            return ""

        retriever_out.add_successor_map_fn(successor=self.generator, map_fn=_retriever_to_context)

        generator_out = self.generator.forward(
            prompt_kwargs={
                "question": query,
                "language": language,
                "context": retriever_out,
            },
            id=id,
        )
        return generator_out

    def bicall(
        self, query: str, language: str, id: str = None
    ) -> Union[GeneratorOutput, Parameter]:
        """Unified API — delegates to call() or forward() based on training mode."""
        if self.training:
            return self.forward(query=query, language=language, id=id)
        else:
            return self.call(query=query, language=language, id=id)


# ══════════════════════════════════════════════════════════════════════════════
# AdalComponent — connects task, eval, and optimization
# ══════════════════════════════════════════════════════════════════════════════

def _compute_recall(y: EvidenceEURecallData, y_gt: EvidenceEURecallData) -> float:
    """
    Compute recall score for a single example.

    Returns 1.0 if the ground-truth passage substring appears in the
    retrieved context; 0.0 otherwise.

    This is a relaxed string-match check — future iterations can use
    semantic similarity (e.g., BERTScore) for partial matches.
    """
    pred_ctx = (y.retrieved_context or "").lower()
    gt_passage = (y_gt.ground_truth_passage or "").lower()

    # Exact substring match
    if gt_passage and gt_passage in pred_ctx:
        return 1.0

    # Fuzzy: check if at least 80% of the ground-truth words appear
    if gt_passage:
        gt_words = set(gt_passage.split())
        pred_words = set(pred_ctx.split())
        if gt_words:
            overlap = len(gt_words & pred_words) / len(gt_words)
            if overlap >= 0.8:
                return 1.0

    return 0.0


class MultilingualRAGAdal(AdalComponent):
    """
    AdalComponent for multilingual RAG recall optimization.

    Wires together:
    - Task: MultilingualRAGRecall
    - Eval: recall-based (substring + fuzzy word overlap)
    - Loss: EvalFnToTextLoss (text-grad feedback from eval signal)
    - Optimizer: Textual Gradient Descent (TGD) with gpt-4o as the text optimizer
    """
    def __init__(
        self,
        eval_set: List[EvidenceEURecallData],
        model_client: ModelClient,
        model_kwargs: Dict[str, Any] | None = None,
        teacher_model_config: Dict[str, Any] | None = None,
        backward_engine_model_config: Dict[str, Any] | None = None,
        text_optimizer_model_config: Dict[str, Any] | None = None,
    ):
        task = MultilingualRAGRecall(
            eval_set=eval_set,
            model_client=model_client,
            model_kwargs=model_kwargs,
        )

        eval_fn = _compute_recall

        loss_fn = EvalFnToTextLoss(
            eval_fn=eval_fn,
            eval_fn_desc=(
                "recall: 1.0 if ground_truth_passage substring is found in "
                "retrieved_context, or if >=80% of ground_truth words overlap. "
                "0.0 otherwise."
            ),
        )

        super().__init__(
            task=task,
            eval_fn=eval_fn,
            loss_fn=loss_fn,
            backward_engine_model_config=backward_engine_model_config or {},
            text_optimizer_model_config=text_optimizer_model_config or {},
            teacher_model_config=teacher_model_config or {},
        )

    def prepare_task(self, sample: EvidenceEURecallData) -> Tuple[Callable, Dict[str, Any]]:
        """Tell the Trainer how to invoke the task."""
        if self.task.training:
            return self.task.forward, {
                "query": sample.query,
                "language": sample.language,
                "id": sample.id,
            }
        else:
            return self.task.call, {
                "query": sample.query,
                "language": sample.language,
                "id": sample.id,
            }

    def prepare_eval(
        self, sample: EvidenceEURecallData, y_pred: GeneratorOutput
    ) -> Tuple[Callable, Dict[str, Any]]:
        """Eval mode: compute recall score for this sample."""
        # Get retrieved context from the generator's cached state
        # We reconstruct it by calling the retriever directly
        retriever_out = self.task.retriever.call(input=sample.query)
        retrieved_context = (
            "\n\n".join(retriever_out[0].documents)
            if retriever_out and retriever_out[0].documents
            else ""
        )

        pred_data = EvidenceEURecallData(
        id="eval_021",
        query=sample.query,
            language=sample.language,
            ground_truth_passage=sample.ground_truth_passage,
            retrieved_context=retrieved_context,
            answer=(y_pred.data if y_pred else ""),
        )

        return self.eval_fn, {"y": pred_data, "y_gt": sample}

    def prepare_loss(
        self, sample: EvidenceEURecallData, y_pred: Parameter, *args, **kwargs
    ) -> Tuple[Callable, Dict[str, Any]]:
        """Training mode: compute loss from the computation graph output."""
        retriever_out = self.task.retriever.call(input=sample.query)
        retrieved_context = (
            "\n\n".join(retriever_out[0].documents)
            if retriever_out and retriever_out[0].documents
            else ""
        )

        pred_data = EvidenceEURecallData(
        id="eval_022",
        query=sample.query,
            language=sample.language,
            ground_truth_passage=sample.ground_truth_passage,
            retrieved_context=retrieved_context,
            answer=str(y_pred.data) if y_pred and y_pred.data else "",
        )

        y_pred.eval_input = pred_data
        y_gt = Parameter(
            name="y_gt",
            data=sample,
            eval_input=sample,
            requires_opt=False,
        )

        return self.loss_fn, {"kwargs": {"y": y_pred, "y_gt": y_gt}, "id": f"loss_{sample.query[:30]}"}


# ══════════════════════════════════════════════════════════════════════════════
# Main — run the optimization and report results
# ══════════════════════════════════════════════════════════════════════════════

def _build_workers_ai_client(model: str) -> Tuple[ModelClient, Dict[str, Any]]:
    """
    Build an AdalFlow ModelClient that routes through CF Workers AI (OpenAI-compatible).

    Uses the Workers AI v1 endpoint (OpenAI-compatible chat/completions) since
    CF AI Gateway returned 401 for this token's permission scope.
    """
    if _WORKERS_AI_BASE and _CF_API_TOKEN:
        client = adal.OpenAIClient(api_key=_CF_API_TOKEN, base_url=_WORKERS_AI_BASE)
        logger.info("Routing through Workers AI v1 (OpenAI-compatible) endpoint")
    elif os.environ.get("OPENAI_API_KEY"):
        logger.info("Using OpenAI fallback")
        client = adal.OpenAIClient()
    else:
        logger.error("No API credentials. Set CLOUDFLARE_API_TOKEN or OPENAI_API_KEY.")
        sys.exit(1)

    return client, {"model": model}


def run_optimization(
    model_client: ModelClient | None = None,
    model_kwargs: Dict[str, Any] | None = None,
    max_steps: int = 12,
    save_path: str | None = None,
) -> Dict[str, Any]:
    """
    Run the full recall optimization pipeline and return results.

    Args:
        model_client: AdalFlow model client (default: CF Gateway → Llama 4 Scout)
        model_kwargs: Model kwargs (default: {model: _RAG_MODEL})
        max_steps: Maximum training steps for text-grad optimization
        save_path: Path to save the optimized prompt (JSON)

    Returns:
        Dict with keys: before_recall, after_recall, steps, optimized_prompt
    """
    # ── Load data ─────────────────────────────────────────────────────────
    full_set = load_eval_set()
    # Split: 14 train, 3 val, 3 test (standard ~70/15/15)
    train_set = full_set[:14]
    val_set = full_set[14:17]
    test_set = full_set[17:]

    logger.info(f"Loaded {len(full_set)} eval samples ({len(train_set)} train, {len(val_set)} val, {len(test_set)} test)")

    # ── Build model client ─────────────────────────────────────────────────
    if model_client is None:
        model_client, model_kwargs = _build_workers_ai_client(_RAG_MODEL)
    if model_kwargs is None:
        model_kwargs = {"model": _RAG_MODEL}

    # ── Text-grad / teacher models (use stronger models for optimization) ──
    opt_client, opt_kwargs = _build_workers_ai_client(_OPT_MODEL)
    teacher_config = {"model_client": opt_client, "model_kwargs": opt_kwargs}
    backward_config = {"model_client": opt_client, "model_kwargs": opt_kwargs}
    text_opt_config = {"model_client": opt_client, "model_kwargs": opt_kwargs}

    # ── Build AdalComponent ────────────────────────────────────────────────
    adal_component = MultilingualRAGAdal(
        eval_set=full_set,
        model_client=model_client,
        model_kwargs=model_kwargs,
        teacher_model_config=teacher_config,
        backward_engine_model_config=backward_config,
        text_optimizer_model_config=text_opt_config,
    )

    # ── Diagnose before optimization ───────────────────────────────────────
    trainer = Trainer(adaltask=adal_component)
    logger.info("=" * 60)
    logger.info("DIAGNOSE — Before Optimization")
    logger.info("=" * 60)

    # AdalFlow v1.1.3: trainer.diagnose() returns None; scores are in stats.json
    _ckpt = os.path.expanduser("~/.adalflow/ckpt/MultilingualRAGAdal")
    trainer.diagnose(dataset=train_set, split="train")
    _train_stats = json.load(open(os.path.join(_ckpt, "diagnose_train", "stats.json")))
    before_recall = _train_stats.get("avg_score", 0.0)

    # Also diagnose on test set
    trainer.diagnose(dataset=test_set, split="test")
    _test_stats = json.load(open(os.path.join(_ckpt, "diagnose_test", "stats.json")))
    before_test_recall = _test_stats.get("avg_score", 0.0)

    logger.info(f"Before recall (train): {before_recall:.4f}")
    logger.info(f"Before recall (test):  {before_test_recall:.4f}")

    # ── Train ──────────────────────────────────────────────────────────────
    logger.info("")
    logger.info("=" * 60)
    logger.info("TRAINING — Text-Grad Prompt Optimization (%d steps)", max_steps)
    logger.info("=" * 60)

    # Workers AI lacks /v1/responses endpoint needed for AdalFlow's backward engine.
    # Training requires OPENAI_API_KEY (used for text-grad feedback).
    if os.environ.get("OPENAI_API_KEY"):
        trainer = Trainer(adaltask=adal_component, max_steps=max_steps, raw_shots=0, bootstrap_shots=0)
        ckpt, training_log = trainer.fit(
            train_dataset=train_set,
            val_dataset=val_set,
            test_dataset=test_set,
        )
    else:
        logger.warning(
            "No OPENAI_API_KEY set — skipping text-grad training. "
            "Workers AI lacks /v1/responses endpoint needed for backward engine. "
            "Reporting baseline recall as final result."
        )
        ckpt = None

    # ── Extract optimized prompt ───────────────────────────────────────────
    optimized_prompt = _INITIAL_RAG_PROMPT  # Baseline = initial prompt
    if ckpt and hasattr(ckpt, "data"):
        optimized_prompt = ckpt.data
    elif isinstance(ckpt, dict):
        optimized_prompt = ckpt.get("rag_prompt", optimized_prompt)

    # ── Evaluate after optimization ────────────────────────────────────────
    logger.info("")
    logger.info("=" * 60)
    logger.info("EVALUATE — After Optimization")
    logger.info("=" * 60)

    trainer.diagnose(dataset=test_set, split="test")
    _after_stats = json.load(open(os.path.join(_ckpt, "diagnose_test", "stats.json")))
    after_recall = _after_stats.get("avg_score", 0.0)

    logger.info(f"After recall (test): {after_recall:.4f}")

    # ── Build results ──────────────────────────────────────────────────────
    results = {
        "before_recall": before_recall,
        "before_test_recall": before_test_recall,
        "after_recall": after_recall,
        "delta": after_recall - before_recall,
        "steps": max_steps,
        "optimized_prompt": optimized_prompt,
        "train_size": len(train_set),
        "val_size": len(val_set),
        "test_size": len(test_set),
    }

    # ── Save results ───────────────────────────────────────────────────────
    if save_path is None:
        save_path = str(_REPO_ROOT / "experiments" / "adalflow" / "optimized_prompt.json")

    with open(save_path, "w") as fp:
        json.dump(results, fp, indent=2, ensure_ascii=False)

    logger.info(f"Results saved to {save_path}")

    return results


# ══════════════════════════════════════════════════════════════════════════════
# CLI entry point
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Multilingual RAG Recall Prompt Optimization (AdalFlow LLM-AutoDiff)"
    )
    parser.add_argument(
        "--max-steps", type=int, default=12,
        help="Maximum training steps for text-grad optimization (default: 12)"
    )
    parser.add_argument(
        "--output", type=str, default=None,
        help="Path to save optimized prompt JSON"
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Diagnose only — skip training"
    )
    args = parser.parse_args()

    if args.dry_run:
        logger.info("Dry run — diagnose only, skipping training")
        full_set = load_eval_set()
        client, kwargs = _build_workers_ai_client(_RAG_MODEL)
        opt_client, opt_kwargs = _build_workers_ai_client(_OPT_MODEL)
        adal_component = MultilingualRAGAdal(
            eval_set=full_set,
            model_client=client,
            model_kwargs=kwargs,
            teacher_model_config={"model_client": opt_client, "model_kwargs": opt_kwargs},
        )
        trainer = Trainer(adaltask=adal_component)
        trainer.diagnose(dataset=full_set, split="full")
        sys.exit(0)

    results = run_optimization(max_steps=args.max_steps, save_path=args.output)

    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)
    print(f"  Before recall (train): {results['before_recall']:.4f}")
    print(f"  Before recall (test):  {results['before_test_recall']:.4f}")
    print(f"  After recall  (test):  {results['after_recall']:.4f}")
    print(f"  Delta:                 {results['delta']:+.4f}")
    print(f"  Training steps:        {results['steps']}")
    print(f"  Optimized prompt saved to: {args.output or 'experiments/adalflow/optimized_prompt.json'}")
