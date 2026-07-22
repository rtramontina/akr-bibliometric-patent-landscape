#!/usr/bin/env Rscript
# Generic figure template. Inputs must be aggregated and redistributable.
suppressPackageStartupMessages(library(ggplot2))
args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 2) stop("Usage: generate_figures.R <annual.csv> <output.pdf>")
d <- read.csv(args[[1]], stringsAsFactors = FALSE)
stopifnot(all(c("year", "count") %in% names(d)))
p <- ggplot(d, aes(x = as.integer(year), y = as.numeric(count))) +
  geom_col(fill = "#2E74B5", width = 0.85) +
  labs(x = "Year", y = "Indexed records", title = "Annual scholarly output") +
  theme_minimal(base_size = 11)
ggsave(args[[2]], p, width = 7.2, height = 4.2, units = "in")

