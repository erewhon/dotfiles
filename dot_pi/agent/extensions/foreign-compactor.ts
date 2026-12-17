/**
 * foreign-compactor: let a bigger model write the compaction summary for
 * sessions that run on a small-window local seat.
 *
 * Why: Pi compacts with the session's own model. Inkling 2 Mini (204,800) and
 * Qwen3.8-Flash-Next (262,144) reach the compaction threshold with only
 * ~16K tokens of room left, so the summary request is the tightest call of
 * the whole session. On 2026-12-17 an Inkling session sat at 188K and timed
 * out four times in a row. DeepSeek V4.1 Flash on the Spark pair has a far
 * larger window and prefills quickly, so it does the summary instead; the
 * session then carries on with its own model on the short context.
 *
 * What it does: on `session_before_compact` (auto threshold, overflow
 * recovery and /compact alike), if the session model matches SESSION_MODELS,
 * it runs Pi's own `compact()` — same prompts, same summary format, same
 * split-turn and file-list handling — against the compactor model and hands
 * the result back. Anything else (other session models, compactor missing
 * from the catalog, no key, request failed) returns nothing, and Pi compacts
 * the way it always did. It never cancels a compaction.
 *
 * Environment:
 *   PI_COMPACT_MODEL       compactor as provider/id
 *                          (default llm-router/deepseek-v4.1-flash-spark)
 *   PI_COMPACT_FOR         regex on the session model id that opts a session in
 *                          (default: inkling | flash-next | flashnext)
 *   PI_COMPACT_FOREIGN=0   switch the extension off
 */

import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";
import { compact } from "@earendil-works/pi-coding-agent";

const [COMPACT_PROVIDER, ...compactIdParts] = (process.env.PI_COMPACT_MODEL || "llm-router/deepseek-v4.1-flash-spark").split("/");
const COMPACT_ID = compactIdParts.join("/");

/** Session models whose compaction is handed to the compactor. */
const SESSION_MODELS = new RegExp(process.env.PI_COMPACT_FOR || "inkling|flash-?next", "i");

const ENABLED = process.env.PI_COMPACT_FOREIGN !== "0";

export default function (pi: ExtensionAPI) {
	if (!ENABLED || !COMPACT_PROVIDER || !COMPACT_ID) return;

	pi.on("session_before_compact", async (event, ctx) => {
		const sessionModel = ctx.model;
		if (!sessionModel || !SESSION_MODELS.test(sessionModel.id)) return;
		// The compactor compacting itself is just the default path.
		if (sessionModel.provider === COMPACT_PROVIDER && sessionModel.id === COMPACT_ID) return;

		const model = ctx.modelRegistry.find(COMPACT_PROVIDER, COMPACT_ID);
		if (!model) {
			ctx.ui.notify(`foreign-compactor: ${COMPACT_PROVIDER}/${COMPACT_ID} is not available, ${sessionModel.id} compacts itself`, "warning");
			return;
		}
		const { preparation, customInstructions, signal } = event;
		// Leave room for the summary prompt and output; a transcript the
		// compactor cannot hold is better left to the default path's own limits.
		if (preparation.tokensBefore > model.contextWindow - model.maxTokens) {
			ctx.ui.notify(`foreign-compactor: ${preparation.tokensBefore.toLocaleString()} tokens do not fit ${model.id}, ${sessionModel.id} compacts itself`, "warning");
			return;
		}

		const auth = await ctx.modelRegistry.getApiKeyAndHeaders(model);
		if (!auth.ok) {
			ctx.ui.notify(`foreign-compactor: no credentials for ${model.id} (${auth.error}), ${sessionModel.id} compacts itself`, "warning");
			return;
		}

		ctx.ui.notify(`Compacting ${preparation.tokensBefore.toLocaleString()} tokens of ${sessionModel.id} context with ${model.id}…`, "info");
		try {
			const result = await compact(
				preparation,
				model,
				auth.apiKey,
				auth.headers as Record<string, string> | undefined,
				customInstructions,
				signal,
				undefined, // thinking level: the seat applies its own budget
				undefined, // default stream function
				auth.env,
			);
			if (!result.summary.trim()) {
				if (!signal.aborted) ctx.ui.notify(`foreign-compactor: ${model.id} returned an empty summary, ${sessionModel.id} compacts itself`, "warning");
				return;
			}
			return { compaction: { ...result, details: { ...(result.details as object | undefined), compactedBy: `${model.provider}/${model.id}` } } };
		} catch (error) {
			if (signal.aborted) return;
			const message = error instanceof Error ? error.message : String(error);
			ctx.ui.notify(`foreign-compactor: ${model.id} failed (${message}), ${sessionModel.id} compacts itself`, "warning");
			return;
		}
	});
}
