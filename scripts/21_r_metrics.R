# Static metrics that need the R parser (nothing is evaluated or executed).
#
# Reads  extraction/scripted/repo_metrics.json  (list of R files per code unit, written by 20_repo_metrics.py)
# Writes extraction/scripted/r_metrics.csv with, per code unit:
#   n_functions, share of code lines inside function definitions      (item 59)
#   maximum and median cyclomatic complexity over functions            (item 60)
#   naming convention of assigned identifiers                          (item 63)
#   lintr messages per 100 lines (default linters), on at most 150 files (item 64)
#
# Run:  Rscript scripts/21_r_metrics.R
suppressPackageStartupMessages({library(jsonlite); library(cyclocomp); library(lintr)})
units <- fromJSON("extraction/scripted/repo_metrics.json", simplifyVector = FALSE)
classify <- function(n) {
  if (grepl("_", n) && !grepl("[.]", n) && !grepl("[a-z][A-Z]", n)) "snake_case"
  else if (grepl("[.]", n) && !grepl("_", n)) "dot.case"
  else if (grepl("[a-z][A-Z]", n) && !grepl("[_.]", n)) "camelCase"
  else if (grepl("[_.]", n) || grepl("[a-z][A-Z]", n)) "combined"
  else "single_word"
}
rows <- list()
for (u in units) {
  files <- unlist(u$r_code_files)
  res <- list(task = u$task, covidence_id = u$covidence_id, n_r_files = length(files), parse_failures = 0L,
              n_functions = 0L, code_lines = 0L, lines_in_functions = 0L, max_cyclocomp = NA_integer_,
              median_cyclocomp = NA_real_, naming = NA_character_, naming_counts = "", lint_messages = NA_integer_,
              lint_lines = 0L, lint_files = 0L, lint_per_100 = NA_real_, top_lints = "")
  if (length(files)) {
    cc <- integer(0); names_seen <- character(0)
    for (f in files) {
      ex <- tryCatch(parse(f, keep.source = TRUE, encoding = "UTF-8"), error = function(e) NULL)
      if (is.null(ex)) { res$parse_failures <- res$parse_failures + 1L; next }
      pd <- tryCatch(getParseData(ex), error = function(e) NULL)
      if (is.null(pd) || !nrow(pd)) next
      tok <- pd[pd$terminal & pd$token != "COMMENT", ]
      code_lines <- sort(unique(tok$line1))
      res$code_lines <- res$code_lines + length(code_lines)
      fn <- pd[pd$token == "FUNCTION" | pd$text == "\\", ]
      if (nrow(fn)) {
        par <- pd[match(fn$parent, pd$id), ]
        infn <- unique(unlist(Map(function(a, b) a:b, par$line1, par$line2)))
        res$lines_in_functions <- res$lines_in_functions + length(intersect(code_lines, infn))
        res$n_functions <- res$n_functions + nrow(fn)
        for (i in seq_len(nrow(par))) {
          txt <- tryCatch(getParseText(pd, par$id[i]), error = function(e) NA)
          if (is.na(txt)) next
          e2 <- tryCatch(parse(text = txt, keep.source = FALSE)[[1]], error = function(e) NULL)
          v <- if (is.null(e2)) NA else tryCatch(cyclocomp(e2), error = function(e) NA)
          if (!is.na(v)) cc <- c(cc, as.integer(v))
        }
      }
      asg <- pd[pd$token %in% c("LEFT_ASSIGN", "EQ_ASSIGN"), ]
      if (nrow(asg)) {
        sib <- pd[pd$parent %in% asg$parent & pd$token == "expr", ]
        first <- sib[!duplicated(sib$parent), ]
        sym <- pd[pd$parent %in% first$id & pd$token == "SYMBOL", "text"]
        names_seen <- c(names_seen, sym)
      }
    }
    if (length(cc)) { res$max_cyclocomp <- max(cc); res$median_cyclocomp <- median(cc) }
    nm <- unique(names_seen)
    if (length(nm)) {
      cl <- table(vapply(nm, classify, ""))
      multi <- cl[setdiff(names(cl), "single_word")]
      res$naming_counts <- paste(names(cl), cl, sep = "=", collapse = "; ")
      res$naming <- if (!length(multi) || sum(multi) < 5) "too_few_names" else if (max(multi) / sum(multi) >= 0.7) names(multi)[which.max(multi)] else "mixed"
    }
    lf <- files[order(file.size(files), decreasing = TRUE)]
    lf <- head(lf[file.size(lf) < 400000], 150)
    msgs <- character(0); nl <- 0L; nf <- 0L
    for (f in lf) {
      l <- tryCatch(lint(f, parse_settings = FALSE), error = function(e) NULL)
      if (is.null(l)) next
      nf <- nf + 1L
      nl <- nl + length(readLines(f, warn = FALSE))
      msgs <- c(msgs, vapply(l, function(x) x$linter, ""))
    }
    if (nf) {
      res$lint_messages <- length(msgs); res$lint_lines <- nl; res$lint_files <- nf
      res$lint_per_100 <- round(100 * length(msgs) / max(nl, 1), 1)
      tp <- head(sort(table(msgs), decreasing = TRUE), 5)
      res$top_lints <- paste(names(tp), tp, sep = "=", collapse = "; ")
    }
  }
  res$function_line_share <- if (res$code_lines) round(res$lines_in_functions / res$code_lines, 3) else NA
  rows[[length(rows) + 1]] <- as.data.frame(res, stringsAsFactors = FALSE)
  cat(u$task, res$n_r_files, "files", res$n_functions, "functions; maxcc", res$max_cyclocomp, "; lint/100", res$lint_per_100, "\n")
}
write.csv(do.call(rbind, rows), "extraction/scripted/r_metrics.csv", row.names = FALSE, na = "")
