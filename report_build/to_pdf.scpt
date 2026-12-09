on run argv
  set src to (item 1 of argv)
  set dst to (item 2 of argv)
  set nm to (item 3 of argv)
  tell application "Microsoft Word"
    open POSIX file src
    delay 3
    set d to document nm
    try
      update (table of contents 1 of d)
    end try
    repaginate d
    try
      update (table of contents 1 of d)
    end try
    save as d file name dst file format format PDF
    close d saving yes
  end tell
end run
