# --------------------------------------------------------------------------
# Entrega final: regenera y verifica todo lo que se entrega.
# Ejecutar desde la raíz del proyecto:  Rscript scripts/render_entrega_final.R
#
#   1. reports/entrega-final/informe-entrega-final.Rmd  -> .html (código visible)
#      (escribe también las figuras y cifras de las láminas y los datos del tablero)
#   2. presentacion/entrega-final/presentacion-final.tex -> .pdf (6 láminas)
#   3. revisa los datos del tablero (dashboard/entrega-final/datos/)
#   4. reports/entrega-final/entrega-moodle/ (los tres archivos que se suben)
# --------------------------------------------------------------------------
invisible(tryCatch(Sys.setlocale("LC_ALL", "C.UTF-8"), error = function(e) NULL))
raiz <- normalizePath(".")
if (!dir.exists(file.path(raiz, "reports", "entrega-final"))) stop("Ejecute este script desde la raíz del proyecto.")

dir_rep <- file.path(raiz, "reports", "entrega-final")
dir_pres <- file.path(raiz, "presentacion", "entrega-final")
informe <- file.path(dir_rep, "informe-entrega-final.Rmd")
html <- sub("\\.Rmd$", ".html", informe)
tex <- file.path(dir_pres, "presentacion-final.tex")
pdf <- sub("\\.tex$", ".pdf", tex)

chequeos <- data.frame(Chequeo = character(0), Resultado = character(0), Detalle = character(0))
anotar <- function(chequeo, ok, detalle = "") {
  chequeos <<- rbind(chequeos, data.frame(Chequeo = chequeo, Resultado = if (isTRUE(ok)) "Cumple" else "FALLA", Detalle = detalle))
  cat(sprintf("  [%s] %s %s\n", if (isTRUE(ok)) "ok" else "FALLA", chequeo, if (nzchar(detalle)) paste0("(", detalle, ")") else ""))
}
paso <- function(txt) cat("\n==", txt, "==\n")

paso("1/4 Informe")
rmarkdown::render(informe, envir = new.env(), quiet = TRUE)
anotar("El informe se tejió", file.exists(html))
verif <- read.csv(file.path(raiz, "outputs", "entrega-final", "tables", "verificaciones_informe.csv"), check.names = FALSE)
anotar("Todas las verificaciones del análisis se cumplen", all(verif$Resultado == "Cumple"), paste(nrow(verif), "verificaciones"))
contenido <- paste(readLines(html, warn = FALSE, encoding = "UTF-8"), collapse = "\n")
anotar("El .html trae el código visible", grepl("code_folding|r code-with-copy|class=\"r\"|sourceCode r", contenido))
anotar("El .html trae las gráficas", length(gregexpr("data:image/png;base64", contenido)[[1]]) >= 10,
       paste(length(gregexpr("data:image/png;base64", contenido)[[1]]), "imágenes"))
estrellas <- length(gregexpr("⭐", contenido, fixed = TRUE)[[1]])
anotar("Los resultados se leen con el formato de estrellas", estrellas >= 40, paste(estrellas, "estrellas"))
rmd_txt <- paste(readLines(informe, warn = FALSE, encoding = "UTF-8"), collapse = "\n")
secciones <- c("# 1 · El encargo", "# 2 · ¿Puedo confiar en los datos?", "# 3 · Lo más importante de componentes principales",
               "# 4 · ¿Qué hay detrás? Factorial con PCFA y PF", "# 5 · ¿Los grupos son distintos?", "# 6 · Lo que no sabemos todavía",
               "# 7 · Lo que le recomendamos")
anotar("El informe tiene las siete secciones de la guía", all(vapply(secciones, grepl, logical(1), x = rmd_txt, fixed = TRUE)))
mb <- file.size(html) / 2^20
anotar("El .html pesa menos de 15 MB", mb < 15, sprintf("%.1f MB", mb))

paso("2/4 Presentación")
dir_previo <- setwd(dir_pres)
for (i in 1:2) {
  salida <- suppressWarnings(system2("pdflatex", c("-interaction=nonstopmode", "-halt-on-error", basename(tex)), stdout = TRUE, stderr = TRUE))
  if (!is.null(attr(salida, "status"))) { setwd(dir_previo); stop("pdflatex falló:\n", paste(tail(salida, 30), collapse = "\n")) }
}
setwd(dir_previo)
log <- readLines(sub("\\.tex$", ".log", tex), warn = FALSE)
paginas <- as.integer(sub(".*\\((\\d+) pages?.*", "\\1", grep("Output written on", log, value = TRUE)))
anotar("El PDF tiene 6 láminas (máximo de la guía)", identical(paginas, 6L), paste(paginas, "páginas"))
anotar("Sin comandos ni cifras sin definir en el .tex", !any(grepl("Undefined control sequence", log)))
desbordes <- as.numeric(sub(".*\\(([0-9.]+)pt too high.*", "\\1", grep("Overfull \\\\vbox", log, value = TRUE)))
anotar("Ninguna lámina se desborda más de 2 pt", all(desbordes <= 2), if (length(desbordes)) paste(desbordes, "pt", collapse = ", ") else "sin desbordes")
texto_tex <- tolower(gsub("%[^\n]*", "", paste(readLines(tex, warn = FALSE, encoding = "UTF-8"), collapse = "\n")))
prohibidas <- c("autovalor", "vector propio", "capacidad", "latente", "demuestra", "eigen", "predice", "produce")
encontradas <- prohibidas[vapply(prohibidas, function(p) grepl(paste0("\\b", p), texto_tex, perl = TRUE), logical(1))]   # «reproduce» no cuenta
anotar("Las láminas no usan jerga ni palabras que restan nota", length(encontradas) == 0,
       if (length(encontradas)) paste(encontradas, collapse = ", ") else "ninguna")

paso("3/4 Tablero")
anotar("Los datos del tablero están", file.exists(file.path(raiz, "dashboard", "entrega-final", "datos", "cifras_final.csv")))
anotar("Los límites del mapa de Colombia están", all(file.exists(file.path(raiz, "dashboard", "entrega-final", "geo",
       c("co_2018_MGN_MPIO_POLITICO.geojson", "co_2018_MGN_DPTO_POLITICO.geojson")))))

paso("4/4 Archivos para Moodle")
dir_moodle <- file.path(dir_rep, "entrega-moodle")
dir.create(dir_moodle, showWarnings = FALSE)
entregables <- c(informe, html, pdf)
invisible(file.copy(entregables, dir_moodle, overwrite = TRUE))
huellas <- if (nzchar(Sys.which("sha256sum"))) sub(" .*", "", system2("sha256sum", shQuote(entregables), stdout = TRUE)) else unname(tools::md5sum(entregables))
writeLines(paste0(huellas, "  ", basename(entregables)), file.path(dir_moodle, "SHA256SUMS.txt"))
write.csv(chequeos, file.path(raiz, "outputs", "entrega-final", "tables", "verificacion_entrega.csv"), row.names = FALSE, fileEncoding = "UTF-8")
cat("\nSe suben a Moodle:\n", paste0("  ", basename(entregables), "\n"), sep = "")
if (any(chequeos$Resultado != "Cumple")) stop("Hay chequeos que fallaron: revise outputs/entrega-final/tables/verificacion_entrega.csv")
cat("\nTodo listo. Tablero:  python -m streamlit run dashboard/entrega-final/app.py\n")
