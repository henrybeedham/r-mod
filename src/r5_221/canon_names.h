/* Canon's addresses and numbers by name. Written by tools/canon_names.py from config/canon_names.tsv: change them there. */
#ifndef R5_CANON_NAMES_H
#define R5_CANON_NAMES_H
#ifdef __ASSEMBLER__
#define CANON_FIXED(number) number /* the same on every firmware */
#else
#define CANON_FIXED(number) number##u
#endif
#ifndef CANON_LINKED /* an image for one firmware: the numbers of EOS R5 firmware 2.2.1 */
#define CANON_NUMBER(symbol, number) CANON_FIXED(number)
#define CANON_ASSERT(condition, text) _Static_assert(condition, text)
#elif defined(__ASSEMBLER__) /* an image for several firmwares: the linker knows the numbers */
#define CANON_NUMBER(symbol, number) symbol
#else
#define CANON_NUMBER(symbol, number) ((unsigned)symbol)
#define CANON_ASSERT(condition, text) _Static_assert(1, text) /* the build for one firmware has compared it */
/* The compiler may believe only what is true of Canon's memory: it changes, and only words are aligned. */
extern unsigned char canon_dialog_count[];
extern unsigned char canon_text_count[];
extern unsigned char canon_stabilizer_angles[] __attribute__((aligned(4)));
extern unsigned char canon_digital_is_period[] __attribute__((aligned(4)));
extern unsigned char canon_digital_is_words_log[] __attribute__((aligned(4)));
extern unsigned char canon_lens_there[] __attribute__((aligned(4)));
extern unsigned char canon_movie_cropping[] __attribute__((aligned(4)));
extern unsigned char canon_lens_ready[] __attribute__((aligned(4)));
extern unsigned char canon_lens_focal[] __attribute__((aligned(4)));
extern unsigned char canon_motion_asleep[] __attribute__((aligned(4)));
extern unsigned char canon_digital_is[] __attribute__((aligned(4)));
extern unsigned char canon_lens_switch[] __attribute__((aligned(4)));
extern unsigned char canon_digital_is_words_state[] __attribute__((aligned(4)));
extern unsigned char canon_motion_clock[] __attribute__((aligned(4)));
extern unsigned char canon_texts[] __attribute__((aligned(4)));
extern unsigned char canon_texts_count[] __attribute__((aligned(4)));
extern unsigned char canon_images_getter[] __attribute__((aligned(4)));
extern unsigned char canon_dialog_table[] __attribute__((aligned(4)));
extern unsigned char canon_gui_display[] __attribute__((aligned(4)));
extern unsigned char canon_gui_mode[] __attribute__((aligned(4)));
extern unsigned char canon_job_state_main[] __attribute__((aligned(4)));
extern unsigned char canon_job_state_sub[] __attribute__((aligned(4)));
extern unsigned char canon_drive_mode[] __attribute__((aligned(4)));
extern unsigned char canon_lens_moves[] __attribute__((aligned(4)));
extern unsigned char canon_lens_target[] __attribute__((aligned(4)));
extern unsigned char canon_lens_told[] __attribute__((aligned(4)));
extern unsigned char canon_display_output[] __attribute__((aligned(4)));
extern unsigned char canon_display_memory_use[] __attribute__((aligned(4)));
extern unsigned char canon_live_view_dialog[] __attribute__((aligned(4)));
extern unsigned char canon_live_view_over[] __attribute__((aligned(4)));
extern unsigned char canon_recording_state[] __attribute__((aligned(4)));
extern unsigned char canon_gui_settings[] __attribute__((aligned(4)));
extern unsigned char canon_gui_develop_state[] __attribute__((aligned(4)));
extern unsigned char canon_gui_timers[] __attribute__((aligned(4)));
extern unsigned char canon_dialog_tag[] __attribute__((aligned(4)));
extern unsigned char canon_dial_functions[] __attribute__((aligned(4)));
extern unsigned char canon_sign_23_shown[] __attribute__((aligned(4)));
extern unsigned char canon_sign_56_shown[] __attribute__((aligned(4)));
extern unsigned char canon_sign_57_shown[] __attribute__((aligned(4)));
extern unsigned char canon_movie_rows[] __attribute__((aligned(4)));
extern unsigned char canon_overview_entry_shown[] __attribute__((aligned(4)));
extern unsigned char canon_submenu[] __attribute__((aligned(4)));
extern unsigned char canon_is_page[] __attribute__((aligned(4)));
extern unsigned char canon_quick_name_shown[] __attribute__((aligned(4)));
extern unsigned char canon_sign_dialog_shown[] __attribute__((aligned(4)));
extern unsigned char canon_list_place[] __attribute__((aligned(4)));
extern unsigned char canon_list_state[] __attribute__((aligned(4)));
extern unsigned char canon_digital_is_limits[] __attribute__((aligned(4)));
extern unsigned char canon_stabilizer_angles_kept[] __attribute__((aligned(4)));
extern unsigned char canon_lens_position[] __attribute__((aligned(4)));
extern unsigned char canon_digital_is_up[] __attribute__((aligned(4)));
extern unsigned char canon_digital_is_side[] __attribute__((aligned(4)));
extern unsigned char canon_lens_shares[] __attribute__((aligned(4)));
extern unsigned char canon_lens_numbers[] __attribute__((aligned(4)));
extern unsigned char canon_lens_data[] __attribute__((aligned(4)));
extern unsigned char canon_lens_live[] __attribute__((aligned(4)));
extern unsigned char canon_submenu_list[] __attribute__((aligned(4)));
extern unsigned char canon_dial_screen[] __attribute__((aligned(4)));
extern unsigned char canon_quick_buttons[] __attribute__((aligned(4)));
extern unsigned char canon_quick_entry_shown[] __attribute__((aligned(4)));
extern unsigned char canon_dial_rows[] __attribute__((aligned(4)));
extern unsigned char canon_list_lines[] __attribute__((aligned(4)));
extern unsigned char canon_hook_digital_is_words[];
extern unsigned char canon_hook_stabilizer_angle[];
extern unsigned char canon_hook_quick_pick[];
extern unsigned char canon_hook_quick_symbol[];
extern unsigned char canon_hook_quick_buttons[];
extern unsigned char canon_hook_value[];
extern unsigned char canon_hook_value_set[];
extern unsigned char canon_hook_choices[];
extern unsigned char canon_hook_submenu_mark[];
extern unsigned char canon_hook_submenu_tap[];
extern unsigned char canon_hook_value_name[];
extern unsigned char canon_hook_is_row[];
extern unsigned char canon_hook_dial_picture[];
extern unsigned char canon_hook_list_lines[];
extern unsigned char canon_dialogs[];
extern unsigned char canon_four_places[];
extern unsigned char canon_lists[];
extern unsigned char canon_images[];
extern unsigned char canon_digital_is_leaks[];
extern unsigned char canon_fio_error[];
extern unsigned char canon_images_find[];
extern unsigned char canon_to_uncached[];
extern unsigned char canon_picture_place[];
extern unsigned char canon_color_of[];
extern unsigned char canon_item_color[];
extern unsigned char canon_item_width[];
extern unsigned char canon_buttons_framed[];
extern unsigned char canon_dialog_place[];
extern unsigned char canon_value_read[];
extern unsigned char canon_setting_set[];
extern unsigned char canon_touch_sound[];
extern unsigned char canon_dialog_set_text[];
extern unsigned char canon_item_show[];
extern unsigned char canon_dialog_draw[];
extern unsigned char canon_dialog_delete[];
extern unsigned char canon_dialog_create[];
extern unsigned char canon_dialog_show[];
extern unsigned char canon_item_data[];
extern unsigned char canon_item_focus[];
extern unsigned char canon_dialog_focus[];
extern unsigned char canon_dialog_pass_keys[];
extern unsigned char canon_dialog_touched[];
extern unsigned char canon_digital_is_read[];
extern unsigned char canon_photo_mode[];
extern unsigned char canon_fio_open[];
extern unsigned char canon_fio_create[];
extern unsigned char canon_fio_remove[];
extern unsigned char canon_fio_read[];
extern unsigned char canon_fio_write_large[];
extern unsigned char canon_fio_close[];
extern unsigned char canon_fio_flush[];
extern unsigned char canon_fio_mount_check[];
extern unsigned char canon_queue_count[];
extern unsigned char canon_map_cpu_buffer[];
extern unsigned char canon_unmap_cpu_buffer[];
extern unsigned char canon_dcache_invalidate[];
extern unsigned char canon_dcache_clean[];
extern unsigned char canon_gui_timer[];
extern unsigned char canon_overview_entry_asks[];
extern unsigned char canon_text_find[];
extern unsigned char canon_submenu_close[];
extern unsigned char canon_submenu_place[];
extern unsigned char canon_help_hide[];
extern unsigned char canon_list_chosen[];
extern unsigned char canon_digital_is_get[];
extern unsigned char canon_digital_is_set[];
extern unsigned char canon_digital_is_help[];
extern unsigned char canon_text_deleted[];
/* The build compiles this with -mlong-calls, because Canon's functions are far away. Ours are near. */
#pragma no_long_calls
#endif

#define CANON_KERNEL_CURRENT_TASK CANON_FIXED(0x00001028) /* kernel word: the running task */
#define CANON_GUI_MODE_IS_PLAYBACK CANON_FIXED(0x00002002) /* value of GUI_MODE in playback */
#define CANON_KERNEL_STACK_FILL CANON_FIXED(0x19980218) /* with this number Canon fills the stack of a task before the task begins */
#define CANON_MICROSECOND_TIMER CANON_FIXED(0xC021000C) /* a timer that Canon keeps running for its log: counts down by one each microsecond; only read */
#define CANON_MOTION_BLOCK CANON_FIXED(0xD9005000) /* memory of the motion sensors and their controller; may be read only while MOTION_CLOCK is 1 */
#define CANON_DIALOG_COUNT CANON_NUMBER(canon_dialog_count, 0x0000026D) /* how many dialogs the table DIALOGS has */
#define CANON_TEXT_COUNT CANON_NUMBER(canon_text_count, 0x00002827) /* how many texts the table TEXTS has */
#define CANON_STABILIZER_ANGLES CANON_NUMBER(canon_stabilizer_angles, 0x00005590) /* loaded by Canon's function at HOOK_STABILIZER_ANGLE */
#define CANON_DIGITAL_IS_PERIOD CANON_NUMBER(canon_digital_is_period, 0x00005610) /* microseconds from picture to picture, as Canon's Digital IS has it */
#define CANON_DIGITAL_IS_WORDS_LOG CANON_NUMBER(canon_digital_is_words_log, 0x00005690) /* loaded by Canon's function at HOOK_DIGITAL_IS_WORDS */
#define CANON_LENS_THERE CANON_NUMBER(canon_lens_there, 0x000056EC) /* second byte: 1 while a lens is on the camera */
#define CANON_MOVIE_CROPPING CANON_NUMBER(canon_movie_cropping, 0x000056F0) /* highest byte: 1 with movie cropping */
#define CANON_LENS_READY CANON_NUMBER(canon_lens_ready, 0x000056F4) /* lowest byte: 1 when lens and body share the work */
#define CANON_LENS_FOCAL CANON_NUMBER(canon_lens_focal, 0x00005758) /* focal length in mm */
#define CANON_MOTION_ASLEEP CANON_NUMBER(canon_motion_asleep, 0x00005818) /* not 0 while the motion sensors sleep */
#define CANON_DIGITAL_IS CANON_NUMBER(canon_digital_is, 0x000058D8) /* Digital IS as Canon has it now: 4 is Enhanced */
#define CANON_LENS_SWITCH CANON_NUMBER(canon_lens_switch, 0x000058E0) /* the stabilizer switch of the lens as Canon has read it */
#define CANON_DIGITAL_IS_WORDS_STATE CANON_NUMBER(canon_digital_is_words_state, 0x00005964) /* loaded by Canon's function at HOOK_DIGITAL_IS_WORDS */
#define CANON_MOTION_CLOCK CANON_NUMBER(canon_motion_clock, 0x00006654) /* 1 while the block of the motion sensors is switched on */
#define CANON_TEXTS CANON_NUMBER(canon_texts, 0x000068D0) /* address of the table of texts in the language in use, one word for each number */
#define CANON_TEXTS_COUNT CANON_NUMBER(canon_texts_count, 0x000068D8) /* how many texts that table has */
#define CANON_IMAGES_GETTER CANON_NUMBER(canon_images_getter, 0x000068EC) /* address of the function that says where Canon's table of pictures is */
#define CANON_DIALOG_TABLE CANON_NUMBER(canon_dialog_table, 0x00006900) /* address of the table in which Canon finds its dialogs by number */
#define CANON_GUI_DISPLAY CANON_NUMBER(canon_gui_display, 0x00008EE0) /* the display of the GUI: 0 rear screen, 1 viewfinder, higher ones on a cable */
#define CANON_GUI_MODE CANON_NUMBER(canon_gui_mode, 0x00008F40) /* what the GUI shows, for example playback */
#define CANON_JOB_STATE_MAIN CANON_NUMBER(canon_job_state_main, 0x0000A0D4) /* state of the photo job, main bits: 0 when nothing is taken or written */
#define CANON_JOB_STATE_SUB CANON_NUMBER(canon_job_state_sub, 0x0000A0D8) /* state of the photo job, further bits */
#define CANON_DRIVE_MODE CANON_NUMBER(canon_drive_mode, 0x0000B9E8) /* the kind of movie or photo that the camera is set to; 28 and 38 are HDR movies */
#define CANON_LENS_MOVES CANON_NUMBER(canon_lens_moves, 0x0000BC90) /* not 0: the lens says where its stabilizer stands */
#define CANON_LENS_TARGET CANON_NUMBER(canon_lens_target, 0x0000BC94) /* not 0: the lens says where its stabilizer wants to go */
#define CANON_LENS_TOLD CANON_NUMBER(canon_lens_told, 0x0000BCB0) /* what the body has told the lens; bit 2 of +4: to correct the edges of a movie by itself */
#define CANON_DISPLAY_OUTPUT CANON_NUMBER(canon_display_output, 0x000106D8) /* the kind of display in use: 0 rear screen, 1 viewfinder, higher ones on a cable */
#define CANON_DISPLAY_MEMORY_USE CANON_NUMBER(canon_display_memory_use, 0x000106EC) /* bit 2: 4K over HDMI is asked for */
#define CANON_LIVE_VIEW_DIALOG CANON_NUMBER(canon_live_view_dialog, 0x00016AD4) /* Canon's dialog of the live view, 0 while there is none */
#define CANON_LIVE_VIEW_OVER CANON_NUMBER(canon_live_view_over, 0x00016AE4) /* what stands over the live picture: 3 Quick Control, 61 a message */
#define CANON_RECORDING_STATE CANON_NUMBER(canon_recording_state, 0x00016DD4) /* movie recording: 0 idle, 1 button pressed, 3 recording */
#define CANON_GUI_SETTINGS CANON_NUMBER(canon_gui_settings, 0x000171DC) /* pointer to the object with the GUI's copy of the settings, +0x18C0 is the aspect ratio */
#define CANON_GUI_DEVELOP_STATE CANON_NUMBER(canon_gui_develop_state, 0x00017454) /* state of a development started in the GUI, 0 when idle */
#define CANON_GUI_TIMERS CANON_NUMBER(canon_gui_timers, 0x000198C8) /* handle of the queue with Canon's free timers for the GUI */
#define CANON_DIALOG_TAG CANON_NUMBER(canon_dialog_tag, 0x000198F4) /* the word with which each living dialog begins */
#define CANON_DIAL_FUNCTIONS CANON_NUMBER(canon_dial_functions, 0x00021F10) /* dialog of the dial functions behind the M-Fn button, 0 while there is none */
#define CANON_SIGN_23_SHOWN CANON_NUMBER(canon_sign_23_shown, 0x00022444) /* Digital IS as the live picture has drawn it last, item 23 */
#define CANON_SIGN_56_SHOWN CANON_NUMBER(canon_sign_56_shown, 0x00022594) /* the same, item 56 */
#define CANON_SIGN_57_SHOWN CANON_NUMBER(canon_sign_57_shown, 0x000225A4) /* the same, item 57 */
#define CANON_MOVIE_ROWS CANON_NUMBER(canon_movie_rows, 0x00030894) /* pointers to Canon's rows about each movie mode: size on the sensor and the part that is shown */
#define CANON_OVERVIEW_ENTRY_SHOWN CANON_NUMBER(canon_overview_entry_shown, 0x00035C44) /* picture that the entry Digital IS of the overview page has drawn last */
#define CANON_SUBMENU CANON_NUMBER(canon_submenu, 0x00036490) /* the page behind that entry: its dialog; +8 not 0 while it closes, +12 second tap, +20 the marked button */
#define CANON_IS_PAGE CANON_NUMBER(canon_is_page, 0x000379AC) /* dialog of the menu page with the row [Digital IS]; +4: not 0 while its rows are not written */
#define CANON_QUICK_NAME_SHOWN CANON_NUMBER(canon_quick_name_shown, 0x0003C260) /* number of the text that Quick Control has drawn last as the name above its buttons */
#define CANON_SIGN_DIALOG_SHOWN CANON_NUMBER(canon_sign_dialog_shown, 0x0003C520) /* the same, in a dialog of its own */
#define CANON_LIST_PLACE CANON_NUMBER(canon_list_place, 0x0003E6A0) /* the open list of the menu: +4 its place in the table LISTS, +8 in the table of lines */
#define CANON_LIST_STATE CANON_NUMBER(canon_list_state, 0x00041400) /* the window of a list in the menu; +0xC: how many lines it has */
#define CANON_DIGITAL_IS_LIMITS CANON_NUMBER(canon_digital_is_limits, 0x00107A2C) /* how far Canon's Digital IS may bend the picture, in counts: left/right, up/down */
#define CANON_STABILIZER_ANGLES_KEPT CANON_NUMBER(canon_stabilizer_angles_kept, 0x00107AE8) /* loaded by Canon's function at HOOK_STABILIZER_ANGLE */
#define CANON_LENS_POSITION CANON_NUMBER(canon_lens_position, 0x00107B3C) /* where the stabilizer of the lens stands: left/right in the low half, up/down in the high one, 1/65536 rad */
#define CANON_DIGITAL_IS_UP CANON_NUMBER(canon_digital_is_up, 0x00108168) /* Canon's record of the bending up/down; +0xC: 1 while it runs */
#define CANON_DIGITAL_IS_SIDE CANON_NUMBER(canon_digital_is_side, 0x00108188) /* Canon's record of the bending left/right; +0xC: 1 while it runs */
#define CANON_LENS_SHARES CANON_NUMBER(canon_lens_shares, 0x001082A0) /* not 0: lens and body share the work of the stabilizer */
#define CANON_LENS_NUMBERS CANON_NUMBER(canon_lens_numbers, 0x001082C0) /* two words with numbers of the kind of lens */
#define CANON_LENS_DATA CANON_NUMBER(canon_lens_data, 0x00130DE8) /* what the lens says about itself: mount, name, kind */
#define CANON_LENS_LIVE CANON_NUMBER(canon_lens_live, 0x00130FB8) /* what the lens says again and again; low half of +0x40: its focal length */
#define CANON_SUBMENU_LIST CANON_NUMBER(canon_submenu_list, 0x0018C780) /* where its values stand, and how many there are */
#define CANON_DIAL_SCREEN CANON_NUMBER(canon_dial_screen, 0x00191C78) /* dialog of the screen behind the M-Fn button, 0 while there is none; also when it opens from the overview page */
#define CANON_QUICK_BUTTONS CANON_NUMBER(canon_quick_buttons, 0x00191EC8) /* the buttons of the open entry of Quick Control: value and page of each, +408 their count, +412 the layout */
#define CANON_QUICK_ENTRY_SHOWN CANON_NUMBER(canon_quick_entry_shown, 0x001923B4) /* value of Digital IS for which Quick Control has drawn its entry last */
#define CANON_DIAL_ROWS CANON_NUMBER(canon_dial_rows, 0x001961CC) /* the settings of that screen, 28 bytes each: number (9 is Digital IS), +4 where its values stand, +12 their count, +16 the one that is set, +20 what draws it */
#define CANON_LIST_LINES CANON_NUMBER(canon_list_lines, 0x001980CC) /* the lines of the open list, 20 bytes each: text, symbol, value, may it be chosen, help */
#define CANON_HOOK_DIGITAL_IS_WORDS CANON_NUMBER(canon_hook_digital_is_words, 0xE04809AE) /* hook calm_edges_words_entry: Canon stores the 12 words that move and bend a movie picture */
#define CANON_HOOK_STABILIZER_ANGLE CANON_NUMBER(canon_hook_stabilizer_angle, 0xE0483130) /* hook calm_edges_angle_entry: Canon has read the angle of the stabilizer for a movie picture */
#define CANON_HOOK_QUICK_PICK CANON_NUMBER(canon_hook_quick_pick, 0xE061622C) /* hook ce_quick_pick_entry: a button of Quick Control was chosen (entry, value) */
#define CANON_HOOK_QUICK_SYMBOL CANON_NUMBER(canon_hook_quick_symbol, 0xE061A89E) /* hook ce_quick_symbol_entry: the picture on a button of Quick Control */
#define CANON_HOOK_QUICK_BUTTONS CANON_NUMBER(canon_hook_quick_buttons, 0xE061AEF0) /* hook ce_quick_buttons_entry: the buttons of an entry of Quick Control */
#define CANON_HOOK_VALUE CANON_NUMBER(canon_hook_value, 0xE07A3514) /* hook ce_value_entry: a setting of the shooting screens is read, the case of Digital IS */
#define CANON_HOOK_VALUE_SET CANON_NUMBER(canon_hook_value_set, 0xE07A3A9A) /* hook ce_value_set_entry: one is set, the case of Digital IS */
#define CANON_HOOK_CHOICES CANON_NUMBER(canon_hook_choices, 0xE0B0F7A0) /* hook ce_choices_entry: which values Digital IS has */
#define CANON_HOOK_SUBMENU_MARK CANON_NUMBER(canon_hook_submenu_mark, 0xE0B77FB0) /* hook ce_submenu_mark_entry: the page of Digital IS marks a button (index) */
#define CANON_HOOK_SUBMENU_TAP CANON_NUMBER(canon_hook_submenu_tap, 0xE0B7827A) /* hook ce_submenu_tap_entry: a finger on a button of that page (item, event) */
#define CANON_HOOK_VALUE_NAME CANON_NUMBER(canon_hook_value_name, 0xE0B9B13A) /* hook ce_name_entry: number of the text for a value of Digital IS */
#define CANON_HOOK_IS_ROW CANON_NUMBER(canon_hook_is_row, 0xE0BD010C) /* hook ce_list_row_entry: the text in the menu row [Digital IS] */
#define CANON_HOOK_DIAL_PICTURE CANON_NUMBER(canon_hook_dial_picture, 0xE0C531BE) /* hook ce_dials_picture_entry: the picture for a value of Digital IS on that screen (value, answer) */
#define CANON_HOOK_LIST_LINES CANON_NUMBER(canon_hook_list_lines, 0xE0C67B48) /* hook ce_list_lines_entry: a list of the menu opens and copies its lines */
#define CANON_DIALOGS CANON_NUMBER(canon_dialogs, 0xE0E37BCC) /* Canon's own table of dialogs: how many, then the way from the table to each */
#define CANON_FOUR_PLACES CANON_NUMBER(canon_four_places, 0xE1FD1464) /* four rectangles for the buttons of such a page, 16 bytes each */
#define CANON_LISTS CANON_NUMBER(canon_lists, 0xE2038B1C) /* Canon's table of the lists in the menu, 48 bytes each; list 8 is Digital IS */
#define CANON_IMAGES CANON_NUMBER(canon_images, 0xE3896C10) /* Canon's table of pictures: how many, then the way from the table to each */
#define CANON_DIGITAL_IS_LEAKS CANON_NUMBER(canon_digital_is_leaks, 0xE3E90E60) /* Canon's table of 200 words: what is left of the angle of the stabilizer after 1/4000 s, in the low half */
#define CANON_FIO_ERROR CANON_NUMBER(canon_fio_error, 0xE01B12A1) /* the error of the last file call of this task: 0x8011 the name is taken, 0x1001 the card is full */
#define CANON_IMAGES_FIND CANON_NUMBER(canon_images_find, 0xE026AF47) /* Canon's function at IMAGES_GETTER */
#define CANON_TO_UNCACHED CANON_NUMBER(canon_to_uncached, 0xE04E1FE1) /* the address of the same memory outside the cache */
#define CANON_PICTURE_PLACE CANON_NUMBER(canon_picture_place, 0xE074F2B5) /* puts a picture in the middle of an item (dialog, picture, 0, width, height, item) */
#define CANON_COLOR_OF CANON_NUMBER(canon_color_of, 0xE0751169) /* color of a button (0, what the finger does) */
#define CANON_ITEM_COLOR CANON_NUMBER(canon_item_color, 0xE07516E9) /* gives an item a color (dialog, color, item) */
#define CANON_ITEM_WIDTH CANON_NUMBER(canon_item_width, 0xE075173D) /* width of an item (dialog, item) */
#define CANON_BUTTONS_FRAMED CANON_NUMBER(canon_buttons_framed, 0xE076A693) /* 1: the buttons of these pages have a back and can be touched */
#define CANON_DIALOG_PLACE CANON_NUMBER(canon_dialog_place, 0xE07923DD) /* puts a dialog on a display (dialog, display) */
#define CANON_VALUE_READ CANON_NUMBER(canon_value_read, 0xE07A343F) /* behind the cases of HOOK_VALUE: gives the word that was read */
#define CANON_SETTING_SET CANON_NUMBER(canon_setting_set, 0xE07A3757) /* sets a setting of the shooting screens (entry, value); 54 is Digital IS */
#define CANON_TOUCH_SOUND CANON_NUMBER(canon_touch_sound, 0xE07A532D) /* the sound of a touch */
#define CANON_DIALOG_SET_TEXT CANON_NUMBER(canon_dialog_set_text, 0xE07C3275) /* writes a text of the table TEXTS into a dialog (dialog, property, number, item) */
#define CANON_ITEM_SHOW CANON_NUMBER(canon_item_show, 0xE07C33D7) /* shows or hides an item (dialog, item, on) */
#define CANON_DIALOG_DRAW CANON_NUMBER(canon_dialog_draw, 0xE07C8329) /* draws what has changed in a dialog */
#define CANON_DIALOG_DELETE CANON_NUMBER(canon_dialog_delete, 0xE07C8BB1) /* deletes a dialog */
#define CANON_DIALOG_CREATE CANON_NUMBER(canon_dialog_create, 0xE07C9911) /* makes a dialog (0, 0, handler, number, context): odd means error */
#define CANON_DIALOG_SHOW CANON_NUMBER(canon_dialog_show, 0xE07C993D) /* shows a dialog */
#define CANON_ITEM_DATA CANON_NUMBER(canon_item_data, 0xE07CA42D) /* gives an item a property (dialog, property, value, bytes, item) */
#define CANON_ITEM_FOCUS CANON_NUMBER(canon_item_focus, 0xE07CA79B) /* gives an item the focus (dialog, item) */
#define CANON_DIALOG_FOCUS CANON_NUMBER(canon_dialog_focus, 0xE07CA8B7) /* which item has the focus (dialog, where to write it, 2 bytes) */
#define CANON_DIALOG_PASS_KEYS CANON_NUMBER(canon_dialog_pass_keys, 0xE07CACE1) /* with 0: a dialog passes on the keys that its handler does not take (dialog, 0) */
#define CANON_DIALOG_TOUCHED CANON_NUMBER(canon_dialog_touched, 0xE07CB077) /* the item under the finger (dialog) */
#define CANON_DIGITAL_IS_READ CANON_NUMBER(canon_digital_is_read, 0xE07D72B9) /* reads Digital IS (where to write it) */
#define CANON_PHOTO_MODE CANON_NUMBER(canon_photo_mode, 0xE07D84B3) /* 1: photo mode, 0: movie mode */
#define CANON_FIO_OPEN CANON_NUMBER(canon_fio_open, 0xE07E1E4B) /* FIO_OpenFile(path, 0): file, or -1 */
#define CANON_FIO_CREATE CANON_NUMBER(canon_fio_create, 0xE07E1F0B) /* FIO_CreateFile(path): file, or -1 */
#define CANON_FIO_REMOVE CANON_NUMBER(canon_fio_remove, 0xE07E207D) /* FIO_RemoveFile(path) */
#define CANON_FIO_READ CANON_NUMBER(canon_fio_read, 0xE07E2111) /* FIO_ReadFile(file, buffer, bytes) */
#define CANON_FIO_WRITE_LARGE CANON_NUMBER(canon_fio_write_large, 0xE07E283F) /* writes from memory given by a 64-bit bus address (file, unused, low, high, bytes) */
#define CANON_FIO_CLOSE CANON_NUMBER(canon_fio_close, 0xE07E2D6F) /* FIO_CloseFile(file) */
#define CANON_FIO_FLUSH CANON_NUMBER(canon_fio_flush, 0xE07E40EF) /* writes everything to the card ("B:/") */
#define CANON_FIO_MOUNT_CHECK CANON_NUMBER(canon_fio_mount_check, 0xE07E4861) /* 1 when the card ("B:/") can be used */
#define CANON_QUEUE_COUNT CANON_NUMBER(canon_queue_count, 0xE07E6D65) /* how many messages are in a queue (queue, address of the number): 0 good */
#define CANON_MAP_CPU_BUFFER CANON_NUMBER(canon_map_cpu_buffer, 0xE07F068B) /* bus address of a buffer, for FIO_READ_LARGE and FIO_WRITE_LARGE */
#define CANON_UNMAP_CPU_BUFFER CANON_NUMBER(canon_unmap_cpu_buffer, 0xE07F0719) /* ends MAP_CPU_BUFFER */
#define CANON_DCACHE_INVALIDATE CANON_NUMBER(canon_dcache_invalidate, 0xE0808DD9) /* gives up a range of the data cache (start, bytes) */
#define CANON_DCACHE_CLEAN CANON_NUMBER(canon_dcache_clean, 0xE0808E41) /* writes a range of the data cache back */
#define CANON_GUI_TIMER CANON_NUMBER(canon_gui_timer, 0xE0A0D775) /* a call on Canon's GUI task after a time (ms, function, function when it is cancelled, argument): odd means error */
#define CANON_OVERVIEW_ENTRY_ASKS CANON_NUMBER(canon_overview_entry_asks, 0xE0ACB3D9) /* return address of the entry Digital IS of the overview page, when it asks for the value to find its picture */
#define CANON_TEXT_FIND CANON_NUMBER(canon_text_find, 0xE0B5D22D) /* where a text begins, in the language in use (number); begins at HOOK_MENU_TEXT */
#define CANON_SUBMENU_CLOSE CANON_NUMBER(canon_submenu_close, 0xE0B78175) /* closes the page of Digital IS (item) */
#define CANON_SUBMENU_PLACE CANON_NUMBER(canon_submenu_place, 0xE0B78AC3) /* puts a button of that page and its four items in a rectangle (rectangle, items) */
#define CANON_HELP_HIDE CANON_NUMBER(canon_help_hide, 0xE0BB3EA5) /* takes the help of such a page away (dialog) */
#define CANON_LIST_CHOSEN CANON_NUMBER(canon_list_chosen, 0xE0C21BC5) /* return address behind the call that sets the value of a list after SET or a tap */
#define CANON_DIGITAL_IS_GET CANON_NUMBER(canon_digital_is_get, 0xE0D34FD1) /* reads the setting [Digital IS]: 0 Off, 1 On, 2 Enhanced */
#define CANON_DIGITAL_IS_SET CANON_NUMBER(canon_digital_is_set, 0xE0D34FE3) /* sets it (value) */
#define CANON_DIGITAL_IS_HELP CANON_NUMBER(canon_digital_is_help, 0xE0D351E9) /* the help below the list [Digital IS] (numbers, texts, count) */
#define CANON_TEXT_DELETED CANON_NUMBER(canon_text_deleted, 0xE350A1E5) /* the text of all numbers that Canon has deleted; only the address is compared */
#endif
