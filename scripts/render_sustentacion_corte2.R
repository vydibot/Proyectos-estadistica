# --------------------------------------------------------------------------
# Sustentación del corte 2: regenera y verifica todo lo que se entrega.
# Ejecutar desde la raíz del proyecto:  Rscript scripts/render_sustentacion_corte2.R
#
#   1. reports/sustentacion-corte-2/informe-decisiones-corte-2.Rmd  -> .html (Moodle),
#      cifras.tex, cifras.csv, tablas y figuras (unos 2 minutos)
#   2. presentacion/sustentacion-corte-2/presentacion-decisiones-corte-2.tex -> .pdf (pdflatex, dos pasadas)
#   3. reports/sustentacion-corte-2/guion-presentacion.Rmd -> .html
#   4. Verificación de la entrega (html autocontenido, 10 diapositivas, palabras que restan, sha256)
#   5. reports/sustentacion-corte-2/informe-completo-sustentacion-corte-2.Rmd -> .html
#   6. Copia de los tres archivos de Moodle en reports/sustentacion-corte-2/entrega-moodle/
# --------------------------------------------------------------------------
raiz <- normalizePath(getwd(), mustWork = TRUE)
if (!file.exists(file.path(raiz, "data", "raw", "educacion_limpio.csv"))) stop("Ejecute este script desde la raíz del proyecto.")
invisible(tryCatch(Sys.setlocale("LC_ALL", "C.UTF-8"), error = function(e) NULL))
dir_rep  <- file.path(raiz, "reports", "sustentacion-corte-2")
dir_pres <- file.path(raiz, "presentacion", "sustentacion-corte-2")
dir_tab  <- file.path(raiz, "outputs", "sustentacion-corte-2", "tables")
dir_fig  <- file.path(raiz, "outputs", "sustentacion-corte-2", "figures")
informe  <- file.path(dir_rep, "informe-decisiones-corte-2.Rmd")
guion    <- file.path(dir_rep, "guion-presentacion.Rmd")
completo <- file.path(dir_rep, "informe-completo-sustentacion-corte-2.Rmd")
tex      <- file.path(dir_pres, "presentacion-decisiones-corte-2.tex")
pdf      <- sub("\\.tex$", ".pdf", tex)
html     <- sub("\\.Rmd$", ".html", informe)

paso <- function(texto) cat("\n==>", texto, "\n")
tejer <- function(rmd) rmarkdown::render(rmd, output_dir = dirname(rmd), quiet = TRUE, envir = new.env(parent = globalenv()))
chequeos <- data.frame(Chequeo = character(0), Resultado = character(0), Detalle = character(0))
anotar <- function(chequeo, ok, detalle = "") {
  chequeos <<- rbind(chequeos, data.frame(Chequeo = chequeo, Resultado = if (isTRUE(ok)) "Cumple" else "FALLA", Detalle = detalle))
  cat(sprintf("   [%s] %s %s\n", if (isTRUE(ok)) "ok" else "FALLA", chequeo, if (nzchar(detalle)) paste0("(", detalle, ")") else ""))
}

paso("1/6 Informe para Moodle (tarda unos 2 minutos)")
tejer(informe)

paso("2/6 Diapositivas en Beamer")
if (!nzchar(Sys.which("pdflatex"))) stop("No se encontró pdflatex. Instale TeX Live o compile el .tex en Overleaf con cifras.tex y figuras/.")
dir_previo <- setwd(dir_pres)
for (pasada in 1:2) {
  salida <- system2("pdflatex", c("-interaction=nonstopmode", "-halt-on-error", basename(tex)), stdout = TRUE, stderr = TRUE)
  if (!is.null(attr(salida, "status"))) { setwd(dir_previo); stop("pdflatex falló:\n", paste(tail(salida, 30), collapse = "\n")) }
}
setwd(dir_previo)
log <- readLines(sub("\\.tex$", ".log", tex), warn = FALSE)
paginas <- as.integer(sub(".*\\((\\d+) pages?.*", "\\1", grep("Output written on", log, value = TRUE)))
anotar("El PDF tiene 10 diapositivas (máximo de la sustentación)", identical(paginas, 10L), paste(paginas, "páginas"))
anotar("Sin comandos ni cifras sin definir en el .tex", !any(grepl("Undefined control sequence|undefined", log)))
desbordes <- as.numeric(sub(".*\\(([0-9.]+)pt too high.*", "\\1", grep("Overfull \\\\vbox", log, value = TRUE)))
anotar("Ninguna diapositiva se desborda más de 2 pt", all(desbordes <= 2), if (length(desbordes)) paste(desbordes, "pt", collapse = ", ") else "sin desbordes")
texto_tex <- tolower(paste(c(readLines(tex, warn = FALSE), readLines(file.path(dir_pres, "cifras.tex"), warn = FALSE)), collapse = " "))
texto_tex <- gsub("%[^\n]*", "", texto_tex)
prohibidas <- c("autovalor", "vector propio", "vectores propios", "capacidad", "latente", "causa", "demuestra", "eigen")
encontradas <- prohibidas[vapply(prohibidas, function(p) grepl(p, texto_tex, fixed = TRUE), logical(1))]
anotar("Las diapositivas no usan palabras que restan nota", length(encontradas) == 0, if (length(encontradas)) paste(encontradas, collapse = ", ") else "ninguna")
# Vista previa de cada diapositiva para el informe completo
dir_vista <- file.path(dir_fig, "laminas")
dir.create(dir_vista, recursive = TRUE, showWarnings = FALSE)
if (nzchar(Sys.which("pdftoppm"))) {
  unlink(list.files(dir_vista, full.names = TRUE))
  system2("pdftoppm", c("-png", "-r", "110", shQuote(pdf), shQuote(file.path(dir_vista, "lamina"))))
}

paso("3/6 Guion de la presentación")
tejer(guion)
tiempos <- read.csv(file.path(dir_tab, "guion_tiempos.csv"), check.names = FALSE)
anotar("El guion cabe en 7:45 y cada diapositiva tiene responsable", sum(tiempos$Segundos) <= 465 && all(nzchar(tiempos$Quién)),
       sprintf("%d:%02d", sum(tiempos$Segundos) %/% 60, sum(tiempos$Segundos) %% 60))
anotar("Hablan los cuatro integrantes", length(unique(tiempos$Quién)) == 4, paste(unique(tiempos$Quién), collapse = ", "))

paso("4/6 Verificación de la entrega")
contenido <- paste(readLines(html, warn = FALSE), collapse = "\n")
externos <- regmatches(contenido, gregexpr("<(script|link|img)[^>]+(src|href)=[\"']https?:[^\"']+", contenido))[[1]]
anotar("El .html abre solo (no carga nada de internet)", length(externos) == 0 && !grepl("@import url\\(\"?https?:", contenido),
       if (length(externos)) paste(length(externos), "recursos externos") else "autocontenido")
mb <- file.size(html) / 2^20
anotar("El .html pesa menos de 15 MB", mb < 15, sprintf("%.1f MB", mb))
anotar("El .html trae las gráficas", length(gregexpr("data:image/png;base64", contenido)[[1]]) >= 15,
       paste(length(gregexpr("data:image/png;base64", contenido)[[1]]), "imágenes"))
decisiones <- read.csv(file.path(dir_tab, "tabla_decisiones.csv"), check.names = FALSE)
anotar("La tabla de decisiones tiene 9 filas y las 4 columnas pedidas",
       nrow(decisiones) == 9 && all(c("Qué decidimos", "Qué otra opción había", "Qué cifra lo sostiene", "Qué le cambia al cliente") %in% names(decisiones)))
rmd_txt <- readLines(informe, warn = FALSE)
anotar("La tabla de decisiones está al principio del .Rmd", grep("^# La tabla de decisiones", rmd_txt)[1] < grep("^# Decisión 1", rmd_txt)[1])
verif <- read.csv(file.path(dir_tab, "verificaciones_informe.csv"), check.names = FALSE)
anotar("Todas las verificaciones del análisis se cumplen", all(verif$Resultado == "Cumple"), paste(nrow(verif), "verificaciones"))

paso("5/6 Informe completo")
entregables <- c(informe, html, pdf)
huellas <- if (nzchar(Sys.which("sha256sum"))) {
  sub(" .*", "", system2("sha256sum", shQuote(entregables), stdout = TRUE))
} else unname(tools::md5sum(entregables))
entrega <- data.frame(Archivo = sub(paste0(raiz, "/"), "", entregables, fixed = TRUE),
                      `Tamaño (KB)` = round(file.size(entregables) / 1024), Huella = huellas, check.names = FALSE)
write.csv(chequeos, file.path(dir_tab, "verificacion_entrega.csv"), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(entrega, file.path(dir_tab, "archivos_entrega.csv"), row.names = FALSE, fileEncoding = "UTF-8")
tejer(completo)

paso("6/6 Archivos para Moodle")
dir_moodle <- file.path(dir_rep, "entrega-moodle")
dir.create(dir_moodle, showWarnings = FALSE)
invisible(file.copy(entregables, dir_moodle, overwrite = TRUE))
writeLines(paste0(entrega$Huella, "  ", basename(entrega$Archivo)), file.path(dir_moodle, "SHA256SUMS.txt"))
cat("\nSe suben a Moodle (viernes 20 de noviembre, 6:00 p. m.):\n", paste0("  ", list.files(dir_moodle, pattern = "\\.(Rmd|html|pdf)$"), "\n"), sep = "")
if (any(chequeos$Resultado != "Cumple")) stop("Hay chequeos que fallaron: revise outputs/sustentacion-corte-2/tables/verificacion_entrega.csv")
cat("\nTodo listo.\n")
