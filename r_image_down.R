# process_images.R
library(tidyverse)
library(googledrive)
library(readxl)
library(writexl)

args <- commandArgs(trailingOnly = TRUE)
input_file <- args[1]
output_file <- args[2]
folder_name <- args[3]

# Read with exact column names
df <- read_xlsx(input_file, .name_repair = "minimal")
colnames(df)[6] <- "Name" 

# Create output folder
output_folder <- file.path(getwd(), folder_name)
dir.create(output_folder, showWarnings = FALSE)

extract_drive_id <- function(url) {
  id_match <- str_match(url, "[-\\w]{25,}")
  return(id_match[1, 1])
}
# Define function to process image links
process_links <- function(links, uid, name, category) {
  if (is.na(links) || links == "") return("")

  link_list <- str_split(links, pattern = ";|,", simplify = TRUE)
  filenames <- c()

  for (i in seq_along(link_list)) {
    file_id <- extract_drive_id(link_list[i])
    if (is.na(file_id) || file_id == "") next

    suffix <- ifelse(length(link_list) > 1, paste0("_", i), "")
    filename <- paste0(uid, "_", name, "_", category, suffix, ".jpg")
    path <- file.path(output_folder, filename)

    tryCatch({
      drive_download(as_id(file_id), path = path, overwrite = TRUE)
      filenames <- c(filenames, filename)
    }, error = function(e) {
      message("Skipping file: ", file_id, " - ", e$message)
    })
  }

  if (length(filenames) == 0) return("")
  return(paste0(paste(filenames, collapse = "; "), "; "))
}
# Replace image links
if (all(c("Individual Unique ID", "Name") %in% names(df))) {
  df$`Oral cavity Photos` <- mapply(process_links, df$`Oral cavity Photos`, df$`Individual Unique ID`, df$Name, MoreArgs = list(category = "Oral"))
  df$`Breast Photos` <- mapply(process_links, df$`Breast Photos`, df$`Individual Unique ID`, df$`Name`, MoreArgs = list(category = "Breast"))
  df$`Releveant images` <- mapply(process_links, df$`Releveant images`, df$`Individual Unique ID`, df$`Name`, MoreArgs = list(category = "Cervical"))
} else {
  stop("Required columns 'Individual Unique ID' and 'Name' not found.")
}

write_xlsx(df, output_file)