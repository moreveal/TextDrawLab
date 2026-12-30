// TextDrawLab | open.mp | #include <open.mp>
// TDL_Create() -> TDL_Show(playerid) -> TDL_Destroy()
new Text:TDL_Text[56];
new TDL_Count;

stock TDL_Destroy()
{
    while (TDL_Count > 0)
    {
        --TDL_Count;
        TextDrawDestroy(TDL_Text[TDL_Count]);
    }
    return 1;
}

stock TDL_Create()
{
    TDL_Destroy();

    TDL_Text[0] = TextDrawCreate(29.0, 28.0, "LD_BUM:blkdot");
    if (TDL_Text[0] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[0], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[0], 5.0, 6.22222);
    TextDrawAlignment(TDL_Text[0], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[0], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[0], false);
    TextDrawBoxColour(TDL_Text[0], 0x00000080);
    TextDrawSetShadow(TDL_Text[0], 0);
    TextDrawSetOutline(TDL_Text[0], 0);
    TextDrawBackgroundColour(TDL_Text[0], 0x000000FF);
    TextDrawFont(TDL_Text[0], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[0], true);
    TextDrawSetSelectable(TDL_Text[0], false);
    TextDrawSetPreviewModel(TDL_Text[0], 411);
    TextDrawSetPreviewRot(TDL_Text[0], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[0], -1, -1);

    TDL_Text[1] = TextDrawCreate(39.0, 28.0, "LD_BUM:blkdot");
    if (TDL_Text[1] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[1], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[1], 5.0, 6.22222);
    TextDrawAlignment(TDL_Text[1], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[1], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[1], false);
    TextDrawBoxColour(TDL_Text[1], 0x00000080);
    TextDrawSetShadow(TDL_Text[1], 0);
    TextDrawSetOutline(TDL_Text[1], 0);
    TextDrawBackgroundColour(TDL_Text[1], 0x000000FF);
    TextDrawFont(TDL_Text[1], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[1], true);
    TextDrawSetSelectable(TDL_Text[1], false);
    TextDrawSetPreviewModel(TDL_Text[1], 411);
    TextDrawSetPreviewRot(TDL_Text[1], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[1], -1, -1);

    TDL_Text[2] = TextDrawCreate(49.0, 28.0, "LD_BUM:blkdot");
    if (TDL_Text[2] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[2], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[2], 5.0, 6.22222);
    TextDrawAlignment(TDL_Text[2], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[2], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[2], false);
    TextDrawBoxColour(TDL_Text[2], 0x00000080);
    TextDrawSetShadow(TDL_Text[2], 0);
    TextDrawSetOutline(TDL_Text[2], 0);
    TextDrawBackgroundColour(TDL_Text[2], 0x000000FF);
    TextDrawFont(TDL_Text[2], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[2], true);
    TextDrawSetSelectable(TDL_Text[2], false);
    TextDrawSetPreviewModel(TDL_Text[2], 411);
    TextDrawSetPreviewRot(TDL_Text[2], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[2], -1, -1);

    TDL_Text[3] = TextDrawCreate(34.0, 34.22222, "LD_BUM:blkdot");
    if (TDL_Text[3] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[3], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[3], 5.0, 6.22222);
    TextDrawAlignment(TDL_Text[3], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[3], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[3], false);
    TextDrawBoxColour(TDL_Text[3], 0x00000080);
    TextDrawSetShadow(TDL_Text[3], 0);
    TextDrawSetOutline(TDL_Text[3], 0);
    TextDrawBackgroundColour(TDL_Text[3], 0x000000FF);
    TextDrawFont(TDL_Text[3], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[3], true);
    TextDrawSetSelectable(TDL_Text[3], false);
    TextDrawSetPreviewModel(TDL_Text[3], 411);
    TextDrawSetPreviewRot(TDL_Text[3], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[3], -1, -1);

    TDL_Text[4] = TextDrawCreate(44.0, 34.22222, "LD_BUM:blkdot");
    if (TDL_Text[4] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[4], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[4], 5.0, 6.22222);
    TextDrawAlignment(TDL_Text[4], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[4], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[4], false);
    TextDrawBoxColour(TDL_Text[4], 0x00000080);
    TextDrawSetShadow(TDL_Text[4], 0);
    TextDrawSetOutline(TDL_Text[4], 0);
    TextDrawBackgroundColour(TDL_Text[4], 0x000000FF);
    TextDrawFont(TDL_Text[4], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[4], true);
    TextDrawSetSelectable(TDL_Text[4], false);
    TextDrawSetPreviewModel(TDL_Text[4], 411);
    TextDrawSetPreviewRot(TDL_Text[4], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[4], -1, -1);

    TDL_Text[5] = TextDrawCreate(29.0, 40.44444, "LD_BUM:blkdot");
    if (TDL_Text[5] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[5], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[5], 5.0, 6.22222);
    TextDrawAlignment(TDL_Text[5], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[5], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[5], false);
    TextDrawBoxColour(TDL_Text[5], 0x00000080);
    TextDrawSetShadow(TDL_Text[5], 0);
    TextDrawSetOutline(TDL_Text[5], 0);
    TextDrawBackgroundColour(TDL_Text[5], 0x000000FF);
    TextDrawFont(TDL_Text[5], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[5], true);
    TextDrawSetSelectable(TDL_Text[5], false);
    TextDrawSetPreviewModel(TDL_Text[5], 411);
    TextDrawSetPreviewRot(TDL_Text[5], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[5], -1, -1);

    TDL_Text[6] = TextDrawCreate(39.0, 40.44444, "LD_BUM:blkdot");
    if (TDL_Text[6] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[6], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[6], 5.0, 6.22222);
    TextDrawAlignment(TDL_Text[6], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[6], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[6], false);
    TextDrawBoxColour(TDL_Text[6], 0x00000080);
    TextDrawSetShadow(TDL_Text[6], 0);
    TextDrawSetOutline(TDL_Text[6], 0);
    TextDrawBackgroundColour(TDL_Text[6], 0x000000FF);
    TextDrawFont(TDL_Text[6], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[6], true);
    TextDrawSetSelectable(TDL_Text[6], false);
    TextDrawSetPreviewModel(TDL_Text[6], 411);
    TextDrawSetPreviewRot(TDL_Text[6], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[6], -1, -1);

    TDL_Text[7] = TextDrawCreate(49.0, 40.44444, "LD_BUM:blkdot");
    if (TDL_Text[7] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[7], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[7], 5.0, 6.22222);
    TextDrawAlignment(TDL_Text[7], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[7], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[7], false);
    TextDrawBoxColour(TDL_Text[7], 0x00000080);
    TextDrawSetShadow(TDL_Text[7], 0);
    TextDrawSetOutline(TDL_Text[7], 0);
    TextDrawBackgroundColour(TDL_Text[7], 0x000000FF);
    TextDrawFont(TDL_Text[7], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[7], true);
    TextDrawSetSelectable(TDL_Text[7], false);
    TextDrawSetPreviewModel(TDL_Text[7], 411);
    TextDrawSetPreviewRot(TDL_Text[7], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[7], -1, -1);

    TDL_Text[8] = TextDrawCreate(64.5, 26.62641, "GARAGE PREVIEWS");
    if (TDL_Text[8] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[8], 0.2905, 2.0732);
    TextDrawTextSize(TDL_Text[8], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[8], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[8], 0xFFF1D8FF);
    TextDrawUseBox(TDL_Text[8], false);
    TextDrawBoxColour(TDL_Text[8], 0x00000080);
    TextDrawSetShadow(TDL_Text[8], 0);
    TextDrawSetOutline(TDL_Text[8], 0);
    TextDrawBackgroundColour(TDL_Text[8], 0x000000FF);
    TextDrawFont(TDL_Text[8], TEXT_DRAW_FONT_2);
    TextDrawSetProportional(TDL_Text[8], true);
    TextDrawSetSelectable(TDL_Text[8], false);
    TextDrawSetPreviewModel(TDL_Text[8], 411);
    TextDrawSetPreviewRot(TDL_Text[8], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[8], -1, -1);

    TDL_Text[9] = TextDrawCreate(611.0, 26.62641, "FONT   /   05");
    if (TDL_Text[9] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[9], 0.2905, 2.0732);
    TextDrawTextSize(TDL_Text[9], 0.0, 90.0);
    TextDrawAlignment(TDL_Text[9], TEXT_DRAW_ALIGN_RIGHT);
    TextDrawColour(TDL_Text[9], 0x95B4B5FF);
    TextDrawUseBox(TDL_Text[9], false);
    TextDrawBoxColour(TDL_Text[9], 0x00000080);
    TextDrawSetShadow(TDL_Text[9], 0);
    TextDrawSetOutline(TDL_Text[9], 0);
    TextDrawBackgroundColour(TDL_Text[9], 0x000000FF);
    TextDrawFont(TDL_Text[9], TEXT_DRAW_FONT_2);
    TextDrawSetProportional(TDL_Text[9], true);
    TextDrawSetSelectable(TDL_Text[9], false);
    TextDrawSetPreviewModel(TDL_Text[9], 411);
    TextDrawSetPreviewRot(TDL_Text[9], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[9], -1, -1);

    TDL_Text[10] = TextDrawCreate(29.0, 61.6, "LD_BUM:blkdot");
    if (TDL_Text[10] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[10], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[10], 582.0, 1.24444);
    TextDrawAlignment(TDL_Text[10], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[10], 0x294952FF);
    TextDrawUseBox(TDL_Text[10], false);
    TextDrawBoxColour(TDL_Text[10], 0x00000080);
    TextDrawSetShadow(TDL_Text[10], 0);
    TextDrawSetOutline(TDL_Text[10], 0);
    TextDrawBackgroundColour(TDL_Text[10], 0x000000FF);
    TextDrawFont(TDL_Text[10], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[10], true);
    TextDrawSetSelectable(TDL_Text[10], false);
    TextDrawSetPreviewModel(TDL_Text[10], 411);
    TextDrawSetPreviewRot(TDL_Text[10], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[10], -1, -1);

    TDL_Text[11] = TextDrawCreate(29.0, 84.50091, "VEHICLE");
    if (TDL_Text[11] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[11], 0.3005, 1.9512);
    TextDrawTextSize(TDL_Text[11], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[11], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[11], 0x95B4B5FF);
    TextDrawUseBox(TDL_Text[11], false);
    TextDrawBoxColour(TDL_Text[11], 0x00000080);
    TextDrawSetShadow(TDL_Text[11], 0);
    TextDrawSetOutline(TDL_Text[11], 0);
    TextDrawBackgroundColour(TDL_Text[11], 0x000000FF);
    TextDrawFont(TDL_Text[11], TEXT_DRAW_FONT_2);
    TextDrawSetProportional(TDL_Text[11], true);
    TextDrawSetSelectable(TDL_Text[11], false);
    TextDrawSetPreviewModel(TDL_Text[11], 411);
    TextDrawSetPreviewRot(TDL_Text[11], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[11], -1, -1);

    TDL_Text[12] = TextDrawCreate(214.0, 83.60581, "411");
    if (TDL_Text[12] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[12], 0.4491, 2.1905);
    TextDrawTextSize(TDL_Text[12], 0.0, 90.0);
    TextDrawAlignment(TDL_Text[12], TEXT_DRAW_ALIGN_RIGHT);
    TextDrawColour(TDL_Text[12], 0xFF793FFF);
    TextDrawUseBox(TDL_Text[12], false);
    TextDrawBoxColour(TDL_Text[12], 0x00000080);
    TextDrawSetShadow(TDL_Text[12], 0);
    TextDrawSetOutline(TDL_Text[12], 0);
    TextDrawBackgroundColour(TDL_Text[12], 0x000000FF);
    TextDrawFont(TDL_Text[12], TEXT_DRAW_FONT_3);
    TextDrawSetProportional(TDL_Text[12], true);
    TextDrawSetSelectable(TDL_Text[12], false);
    TextDrawSetPreviewModel(TDL_Text[12], 411);
    TextDrawSetPreviewRot(TDL_Text[12], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[12], -1, -1);

    TDL_Text[13] = TextDrawCreate(29.0, 119.46667, "LD_BUM:blkdot");
    if (TDL_Text[13] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[13], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[13], 185.0, 230.22222);
    TextDrawAlignment(TDL_Text[13], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[13], 0x102D36FF);
    TextDrawUseBox(TDL_Text[13], false);
    TextDrawBoxColour(TDL_Text[13], 0x00000080);
    TextDrawSetShadow(TDL_Text[13], 0);
    TextDrawSetOutline(TDL_Text[13], 0);
    TextDrawBackgroundColour(TDL_Text[13], 0x000000FF);
    TextDrawFont(TDL_Text[13], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[13], true);
    TextDrawSetSelectable(TDL_Text[13], false);
    TextDrawSetPreviewModel(TDL_Text[13], 411);
    TextDrawSetPreviewRot(TDL_Text[13], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[13], -1, -1);

    TDL_Text[14] = TextDrawCreate(29.0, 119.46667, "LD_BUM:blkdot");
    if (TDL_Text[14] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[14], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[14], 10.5, 1.86667);
    TextDrawAlignment(TDL_Text[14], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[14], 0xFF793FFF);
    TextDrawUseBox(TDL_Text[14], false);
    TextDrawBoxColour(TDL_Text[14], 0x00000080);
    TextDrawSetShadow(TDL_Text[14], 0);
    TextDrawSetOutline(TDL_Text[14], 0);
    TextDrawBackgroundColour(TDL_Text[14], 0x000000FF);
    TextDrawFont(TDL_Text[14], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[14], true);
    TextDrawSetSelectable(TDL_Text[14], false);
    TextDrawSetPreviewModel(TDL_Text[14], 411);
    TextDrawSetPreviewRot(TDL_Text[14], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[14], -1, -1);

    TDL_Text[15] = TextDrawCreate(29.0, 119.46667, "LD_BUM:blkdot");
    if (TDL_Text[15] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[15], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[15], 1.5, 13.06667);
    TextDrawAlignment(TDL_Text[15], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[15], 0xFF793FFF);
    TextDrawUseBox(TDL_Text[15], false);
    TextDrawBoxColour(TDL_Text[15], 0x00000080);
    TextDrawSetShadow(TDL_Text[15], 0);
    TextDrawSetOutline(TDL_Text[15], 0);
    TextDrawBackgroundColour(TDL_Text[15], 0x000000FF);
    TextDrawFont(TDL_Text[15], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[15], true);
    TextDrawSetSelectable(TDL_Text[15], false);
    TextDrawSetPreviewModel(TDL_Text[15], 411);
    TextDrawSetPreviewRot(TDL_Text[15], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[15], -1, -1);

    TDL_Text[16] = TextDrawCreate(29.0, 347.82222, "LD_BUM:blkdot");
    if (TDL_Text[16] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[16], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[16], 10.5, 1.86667);
    TextDrawAlignment(TDL_Text[16], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[16], 0xFF793FFF);
    TextDrawUseBox(TDL_Text[16], false);
    TextDrawBoxColour(TDL_Text[16], 0x00000080);
    TextDrawSetShadow(TDL_Text[16], 0);
    TextDrawSetOutline(TDL_Text[16], 0);
    TextDrawBackgroundColour(TDL_Text[16], 0x000000FF);
    TextDrawFont(TDL_Text[16], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[16], true);
    TextDrawSetSelectable(TDL_Text[16], false);
    TextDrawSetPreviewModel(TDL_Text[16], 411);
    TextDrawSetPreviewRot(TDL_Text[16], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[16], -1, -1);

    TDL_Text[17] = TextDrawCreate(29.0, 336.62222, "LD_BUM:blkdot");
    if (TDL_Text[17] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[17], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[17], 1.5, 13.06667);
    TextDrawAlignment(TDL_Text[17], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[17], 0xFF793FFF);
    TextDrawUseBox(TDL_Text[17], false);
    TextDrawBoxColour(TDL_Text[17], 0x00000080);
    TextDrawSetShadow(TDL_Text[17], 0);
    TextDrawSetOutline(TDL_Text[17], 0);
    TextDrawBackgroundColour(TDL_Text[17], 0x000000FF);
    TextDrawFont(TDL_Text[17], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[17], true);
    TextDrawSetSelectable(TDL_Text[17], false);
    TextDrawSetPreviewModel(TDL_Text[17], 411);
    TextDrawSetPreviewRot(TDL_Text[17], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[17], -1, -1);

    TDL_Text[18] = TextDrawCreate(203.5, 119.46667, "LD_BUM:blkdot");
    if (TDL_Text[18] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[18], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[18], 10.5, 1.86667);
    TextDrawAlignment(TDL_Text[18], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[18], 0xFF793FFF);
    TextDrawUseBox(TDL_Text[18], false);
    TextDrawBoxColour(TDL_Text[18], 0x00000080);
    TextDrawSetShadow(TDL_Text[18], 0);
    TextDrawSetOutline(TDL_Text[18], 0);
    TextDrawBackgroundColour(TDL_Text[18], 0x000000FF);
    TextDrawFont(TDL_Text[18], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[18], true);
    TextDrawSetSelectable(TDL_Text[18], false);
    TextDrawSetPreviewModel(TDL_Text[18], 411);
    TextDrawSetPreviewRot(TDL_Text[18], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[18], -1, -1);

    TDL_Text[19] = TextDrawCreate(212.5, 119.46667, "LD_BUM:blkdot");
    if (TDL_Text[19] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[19], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[19], 1.5, 13.06667);
    TextDrawAlignment(TDL_Text[19], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[19], 0xFF793FFF);
    TextDrawUseBox(TDL_Text[19], false);
    TextDrawBoxColour(TDL_Text[19], 0x00000080);
    TextDrawSetShadow(TDL_Text[19], 0);
    TextDrawSetOutline(TDL_Text[19], 0);
    TextDrawBackgroundColour(TDL_Text[19], 0x000000FF);
    TextDrawFont(TDL_Text[19], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[19], true);
    TextDrawSetSelectable(TDL_Text[19], false);
    TextDrawSetPreviewModel(TDL_Text[19], 411);
    TextDrawSetPreviewRot(TDL_Text[19], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[19], -1, -1);

    TDL_Text[20] = TextDrawCreate(203.5, 347.82222, "LD_BUM:blkdot");
    if (TDL_Text[20] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[20], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[20], 10.5, 1.86667);
    TextDrawAlignment(TDL_Text[20], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[20], 0xFF793FFF);
    TextDrawUseBox(TDL_Text[20], false);
    TextDrawBoxColour(TDL_Text[20], 0x00000080);
    TextDrawSetShadow(TDL_Text[20], 0);
    TextDrawSetOutline(TDL_Text[20], 0);
    TextDrawBackgroundColour(TDL_Text[20], 0x000000FF);
    TextDrawFont(TDL_Text[20], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[20], true);
    TextDrawSetSelectable(TDL_Text[20], false);
    TextDrawSetPreviewModel(TDL_Text[20], 411);
    TextDrawSetPreviewRot(TDL_Text[20], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[20], -1, -1);

    TDL_Text[21] = TextDrawCreate(212.5, 336.62222, "LD_BUM:blkdot");
    if (TDL_Text[21] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[21], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[21], 1.5, 13.06667);
    TextDrawAlignment(TDL_Text[21], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[21], 0xFF793FFF);
    TextDrawUseBox(TDL_Text[21], false);
    TextDrawBoxColour(TDL_Text[21], 0x00000080);
    TextDrawSetShadow(TDL_Text[21], 0);
    TextDrawSetOutline(TDL_Text[21], 0);
    TextDrawBackgroundColour(TDL_Text[21], 0x000000FF);
    TextDrawFont(TDL_Text[21], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[21], true);
    TextDrawSetSelectable(TDL_Text[21], false);
    TextDrawSetPreviewModel(TDL_Text[21], 411);
    TextDrawSetPreviewRot(TDL_Text[21], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[21], -1, -1);

    TDL_Text[22] = TextDrawCreate(35.0, 126.93333, "Preview");
    if (TDL_Text[22] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[22], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[22], 173.0, 215.28889);
    TextDrawAlignment(TDL_Text[22], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[22], 0xFFFFFFFF);
    TextDrawUseBox(TDL_Text[22], false);
    TextDrawBoxColour(TDL_Text[22], 0x00000080);
    TextDrawSetShadow(TDL_Text[22], 0);
    TextDrawSetOutline(TDL_Text[22], 0);
    TextDrawBackgroundColour(TDL_Text[22], 0x00000000);
    TextDrawFont(TDL_Text[22], TEXT_DRAW_FONT_MODEL_PREVIEW);
    TextDrawSetProportional(TDL_Text[22], true);
    TextDrawSetSelectable(TDL_Text[22], false);
    TextDrawSetPreviewModel(TDL_Text[22], 411);
    TextDrawSetPreviewRot(TDL_Text[22], -12.0, 0.0, -36.0, 1.08);
    TextDrawSetPreviewVehicleColours(TDL_Text[22], 6, 1);

    TDL_Text[23] = TextDrawCreate(29.0, 363.81312, "INFERNUS");
    if (TDL_Text[23] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[23], 0.6443, 3.1429);
    TextDrawTextSize(TDL_Text[23], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[23], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[23], 0xFFF1D8FF);
    TextDrawUseBox(TDL_Text[23], false);
    TextDrawBoxColour(TDL_Text[23], 0x00000080);
    TextDrawSetShadow(TDL_Text[23], 0);
    TextDrawSetOutline(TDL_Text[23], 0);
    TextDrawBackgroundColour(TDL_Text[23], 0x000000FF);
    TextDrawFont(TDL_Text[23], TEXT_DRAW_FONT_3);
    TextDrawSetProportional(TDL_Text[23], true);
    TextDrawSetSelectable(TDL_Text[23], false);
    TextDrawSetPreviewModel(TDL_Text[23], 411);
    TextDrawSetPreviewRot(TDL_Text[23], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[23], -1, -1);

    TDL_Text[24] = TextDrawCreate(29.0, 402.46379, "ZOOM   1.08");
    if (TDL_Text[24] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[24], 0.2817, 1.8293);
    TextDrawTextSize(TDL_Text[24], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[24], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[24], 0x95B4B5FF);
    TextDrawUseBox(TDL_Text[24], false);
    TextDrawBoxColour(TDL_Text[24], 0x00000080);
    TextDrawSetShadow(TDL_Text[24], 0);
    TextDrawSetOutline(TDL_Text[24], 0);
    TextDrawBackgroundColour(TDL_Text[24], 0x000000FF);
    TextDrawFont(TDL_Text[24], TEXT_DRAW_FONT_2);
    TextDrawSetProportional(TDL_Text[24], true);
    TextDrawSetSelectable(TDL_Text[24], false);
    TextDrawSetPreviewModel(TDL_Text[24], 411);
    TextDrawSetPreviewRot(TDL_Text[24], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[24], -1, -1);

    TDL_Text[25] = TextDrawCreate(214.0, 402.46379, "Z   -36");
    if (TDL_Text[25] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[25], 0.2817, 1.8293);
    TextDrawTextSize(TDL_Text[25], 0.0, 90.0);
    TextDrawAlignment(TDL_Text[25], TEXT_DRAW_ALIGN_RIGHT);
    TextDrawColour(TDL_Text[25], 0xFF793FFF);
    TextDrawUseBox(TDL_Text[25], false);
    TextDrawBoxColour(TDL_Text[25], 0x00000080);
    TextDrawSetShadow(TDL_Text[25], 0);
    TextDrawSetOutline(TDL_Text[25], 0);
    TextDrawBackgroundColour(TDL_Text[25], 0x000000FF);
    TextDrawFont(TDL_Text[25], TEXT_DRAW_FONT_2);
    TextDrawSetProportional(TDL_Text[25], true);
    TextDrawSetSelectable(TDL_Text[25], false);
    TextDrawSetPreviewModel(TDL_Text[25], 411);
    TextDrawSetPreviewRot(TDL_Text[25], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[25], -1, -1);

    TDL_Text[26] = TextDrawCreate(227.5, 84.50091, "SKIN");
    if (TDL_Text[26] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[26], 0.3005, 1.9512);
    TextDrawTextSize(TDL_Text[26], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[26], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[26], 0x95B4B5FF);
    TextDrawUseBox(TDL_Text[26], false);
    TextDrawBoxColour(TDL_Text[26], 0x00000080);
    TextDrawSetShadow(TDL_Text[26], 0);
    TextDrawSetOutline(TDL_Text[26], 0);
    TextDrawBackgroundColour(TDL_Text[26], 0x000000FF);
    TextDrawFont(TDL_Text[26], TEXT_DRAW_FONT_2);
    TextDrawSetProportional(TDL_Text[26], true);
    TextDrawSetSelectable(TDL_Text[26], false);
    TextDrawSetPreviewModel(TDL_Text[26], 411);
    TextDrawSetPreviewRot(TDL_Text[26], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[26], -1, -1);

    TDL_Text[27] = TextDrawCreate(412.5, 83.60581, "7");
    if (TDL_Text[27] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[27], 0.4491, 2.1905);
    TextDrawTextSize(TDL_Text[27], 0.0, 90.0);
    TextDrawAlignment(TDL_Text[27], TEXT_DRAW_ALIGN_RIGHT);
    TextDrawColour(TDL_Text[27], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[27], false);
    TextDrawBoxColour(TDL_Text[27], 0x00000080);
    TextDrawSetShadow(TDL_Text[27], 0);
    TextDrawSetOutline(TDL_Text[27], 0);
    TextDrawBackgroundColour(TDL_Text[27], 0x000000FF);
    TextDrawFont(TDL_Text[27], TEXT_DRAW_FONT_3);
    TextDrawSetProportional(TDL_Text[27], true);
    TextDrawSetSelectable(TDL_Text[27], false);
    TextDrawSetPreviewModel(TDL_Text[27], 411);
    TextDrawSetPreviewRot(TDL_Text[27], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[27], -1, -1);

    TDL_Text[28] = TextDrawCreate(227.5, 119.46667, "LD_BUM:blkdot");
    if (TDL_Text[28] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[28], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[28], 185.0, 230.22222);
    TextDrawAlignment(TDL_Text[28], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[28], 0x102D36FF);
    TextDrawUseBox(TDL_Text[28], false);
    TextDrawBoxColour(TDL_Text[28], 0x00000080);
    TextDrawSetShadow(TDL_Text[28], 0);
    TextDrawSetOutline(TDL_Text[28], 0);
    TextDrawBackgroundColour(TDL_Text[28], 0x000000FF);
    TextDrawFont(TDL_Text[28], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[28], true);
    TextDrawSetSelectable(TDL_Text[28], false);
    TextDrawSetPreviewModel(TDL_Text[28], 411);
    TextDrawSetPreviewRot(TDL_Text[28], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[28], -1, -1);

    TDL_Text[29] = TextDrawCreate(227.5, 119.46667, "LD_BUM:blkdot");
    if (TDL_Text[29] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[29], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[29], 10.5, 1.86667);
    TextDrawAlignment(TDL_Text[29], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[29], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[29], false);
    TextDrawBoxColour(TDL_Text[29], 0x00000080);
    TextDrawSetShadow(TDL_Text[29], 0);
    TextDrawSetOutline(TDL_Text[29], 0);
    TextDrawBackgroundColour(TDL_Text[29], 0x000000FF);
    TextDrawFont(TDL_Text[29], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[29], true);
    TextDrawSetSelectable(TDL_Text[29], false);
    TextDrawSetPreviewModel(TDL_Text[29], 411);
    TextDrawSetPreviewRot(TDL_Text[29], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[29], -1, -1);

    TDL_Text[30] = TextDrawCreate(227.5, 119.46667, "LD_BUM:blkdot");
    if (TDL_Text[30] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[30], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[30], 1.5, 13.06667);
    TextDrawAlignment(TDL_Text[30], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[30], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[30], false);
    TextDrawBoxColour(TDL_Text[30], 0x00000080);
    TextDrawSetShadow(TDL_Text[30], 0);
    TextDrawSetOutline(TDL_Text[30], 0);
    TextDrawBackgroundColour(TDL_Text[30], 0x000000FF);
    TextDrawFont(TDL_Text[30], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[30], true);
    TextDrawSetSelectable(TDL_Text[30], false);
    TextDrawSetPreviewModel(TDL_Text[30], 411);
    TextDrawSetPreviewRot(TDL_Text[30], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[30], -1, -1);

    TDL_Text[31] = TextDrawCreate(227.5, 347.82222, "LD_BUM:blkdot");
    if (TDL_Text[31] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[31], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[31], 10.5, 1.86667);
    TextDrawAlignment(TDL_Text[31], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[31], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[31], false);
    TextDrawBoxColour(TDL_Text[31], 0x00000080);
    TextDrawSetShadow(TDL_Text[31], 0);
    TextDrawSetOutline(TDL_Text[31], 0);
    TextDrawBackgroundColour(TDL_Text[31], 0x000000FF);
    TextDrawFont(TDL_Text[31], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[31], true);
    TextDrawSetSelectable(TDL_Text[31], false);
    TextDrawSetPreviewModel(TDL_Text[31], 411);
    TextDrawSetPreviewRot(TDL_Text[31], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[31], -1, -1);

    TDL_Text[32] = TextDrawCreate(227.5, 336.62222, "LD_BUM:blkdot");
    if (TDL_Text[32] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[32], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[32], 1.5, 13.06667);
    TextDrawAlignment(TDL_Text[32], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[32], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[32], false);
    TextDrawBoxColour(TDL_Text[32], 0x00000080);
    TextDrawSetShadow(TDL_Text[32], 0);
    TextDrawSetOutline(TDL_Text[32], 0);
    TextDrawBackgroundColour(TDL_Text[32], 0x000000FF);
    TextDrawFont(TDL_Text[32], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[32], true);
    TextDrawSetSelectable(TDL_Text[32], false);
    TextDrawSetPreviewModel(TDL_Text[32], 411);
    TextDrawSetPreviewRot(TDL_Text[32], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[32], -1, -1);

    TDL_Text[33] = TextDrawCreate(402.0, 119.46667, "LD_BUM:blkdot");
    if (TDL_Text[33] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[33], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[33], 10.5, 1.86667);
    TextDrawAlignment(TDL_Text[33], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[33], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[33], false);
    TextDrawBoxColour(TDL_Text[33], 0x00000080);
    TextDrawSetShadow(TDL_Text[33], 0);
    TextDrawSetOutline(TDL_Text[33], 0);
    TextDrawBackgroundColour(TDL_Text[33], 0x000000FF);
    TextDrawFont(TDL_Text[33], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[33], true);
    TextDrawSetSelectable(TDL_Text[33], false);
    TextDrawSetPreviewModel(TDL_Text[33], 411);
    TextDrawSetPreviewRot(TDL_Text[33], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[33], -1, -1);

    TDL_Text[34] = TextDrawCreate(411.0, 119.46667, "LD_BUM:blkdot");
    if (TDL_Text[34] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[34], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[34], 1.5, 13.06667);
    TextDrawAlignment(TDL_Text[34], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[34], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[34], false);
    TextDrawBoxColour(TDL_Text[34], 0x00000080);
    TextDrawSetShadow(TDL_Text[34], 0);
    TextDrawSetOutline(TDL_Text[34], 0);
    TextDrawBackgroundColour(TDL_Text[34], 0x000000FF);
    TextDrawFont(TDL_Text[34], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[34], true);
    TextDrawSetSelectable(TDL_Text[34], false);
    TextDrawSetPreviewModel(TDL_Text[34], 411);
    TextDrawSetPreviewRot(TDL_Text[34], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[34], -1, -1);

    TDL_Text[35] = TextDrawCreate(402.0, 347.82222, "LD_BUM:blkdot");
    if (TDL_Text[35] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[35], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[35], 10.5, 1.86667);
    TextDrawAlignment(TDL_Text[35], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[35], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[35], false);
    TextDrawBoxColour(TDL_Text[35], 0x00000080);
    TextDrawSetShadow(TDL_Text[35], 0);
    TextDrawSetOutline(TDL_Text[35], 0);
    TextDrawBackgroundColour(TDL_Text[35], 0x000000FF);
    TextDrawFont(TDL_Text[35], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[35], true);
    TextDrawSetSelectable(TDL_Text[35], false);
    TextDrawSetPreviewModel(TDL_Text[35], 411);
    TextDrawSetPreviewRot(TDL_Text[35], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[35], -1, -1);

    TDL_Text[36] = TextDrawCreate(411.0, 336.62222, "LD_BUM:blkdot");
    if (TDL_Text[36] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[36], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[36], 1.5, 13.06667);
    TextDrawAlignment(TDL_Text[36], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[36], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[36], false);
    TextDrawBoxColour(TDL_Text[36], 0x00000080);
    TextDrawSetShadow(TDL_Text[36], 0);
    TextDrawSetOutline(TDL_Text[36], 0);
    TextDrawBackgroundColour(TDL_Text[36], 0x000000FF);
    TextDrawFont(TDL_Text[36], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[36], true);
    TextDrawSetSelectable(TDL_Text[36], false);
    TextDrawSetPreviewModel(TDL_Text[36], 411);
    TextDrawSetPreviewRot(TDL_Text[36], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[36], -1, -1);

    TDL_Text[37] = TextDrawCreate(233.5, 126.93333, "Preview");
    if (TDL_Text[37] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[37], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[37], 173.0, 215.28889);
    TextDrawAlignment(TDL_Text[37], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[37], 0xFFFFFFFF);
    TextDrawUseBox(TDL_Text[37], false);
    TextDrawBoxColour(TDL_Text[37], 0x00000080);
    TextDrawSetShadow(TDL_Text[37], 0);
    TextDrawSetOutline(TDL_Text[37], 0);
    TextDrawBackgroundColour(TDL_Text[37], 0x00000000);
    TextDrawFont(TDL_Text[37], TEXT_DRAW_FONT_MODEL_PREVIEW);
    TextDrawSetProportional(TDL_Text[37], true);
    TextDrawSetSelectable(TDL_Text[37], false);
    TextDrawSetPreviewModel(TDL_Text[37], 7);
    TextDrawSetPreviewRot(TDL_Text[37], 0.0, 0.0, 20.0, 1.05);
    TextDrawSetPreviewVehicleColours(TDL_Text[37], -1, -1);

    TDL_Text[38] = TextDrawCreate(227.5, 363.81312, "CIVILIAN");
    if (TDL_Text[38] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[38], 0.6443, 3.1429);
    TextDrawTextSize(TDL_Text[38], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[38], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[38], 0xFFF1D8FF);
    TextDrawUseBox(TDL_Text[38], false);
    TextDrawBoxColour(TDL_Text[38], 0x00000080);
    TextDrawSetShadow(TDL_Text[38], 0);
    TextDrawSetOutline(TDL_Text[38], 0);
    TextDrawBackgroundColour(TDL_Text[38], 0x000000FF);
    TextDrawFont(TDL_Text[38], TEXT_DRAW_FONT_3);
    TextDrawSetProportional(TDL_Text[38], true);
    TextDrawSetSelectable(TDL_Text[38], false);
    TextDrawSetPreviewModel(TDL_Text[38], 411);
    TextDrawSetPreviewRot(TDL_Text[38], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[38], -1, -1);

    TDL_Text[39] = TextDrawCreate(227.5, 402.46379, "ZOOM   1.05");
    if (TDL_Text[39] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[39], 0.2817, 1.8293);
    TextDrawTextSize(TDL_Text[39], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[39], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[39], 0x95B4B5FF);
    TextDrawUseBox(TDL_Text[39], false);
    TextDrawBoxColour(TDL_Text[39], 0x00000080);
    TextDrawSetShadow(TDL_Text[39], 0);
    TextDrawSetOutline(TDL_Text[39], 0);
    TextDrawBackgroundColour(TDL_Text[39], 0x000000FF);
    TextDrawFont(TDL_Text[39], TEXT_DRAW_FONT_2);
    TextDrawSetProportional(TDL_Text[39], true);
    TextDrawSetSelectable(TDL_Text[39], false);
    TextDrawSetPreviewModel(TDL_Text[39], 411);
    TextDrawSetPreviewRot(TDL_Text[39], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[39], -1, -1);

    TDL_Text[40] = TextDrawCreate(412.5, 402.46379, "Z   +20");
    if (TDL_Text[40] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[40], 0.2817, 1.8293);
    TextDrawTextSize(TDL_Text[40], 0.0, 90.0);
    TextDrawAlignment(TDL_Text[40], TEXT_DRAW_ALIGN_RIGHT);
    TextDrawColour(TDL_Text[40], 0x64E3CDFF);
    TextDrawUseBox(TDL_Text[40], false);
    TextDrawBoxColour(TDL_Text[40], 0x00000080);
    TextDrawSetShadow(TDL_Text[40], 0);
    TextDrawSetOutline(TDL_Text[40], 0);
    TextDrawBackgroundColour(TDL_Text[40], 0x000000FF);
    TextDrawFont(TDL_Text[40], TEXT_DRAW_FONT_2);
    TextDrawSetProportional(TDL_Text[40], true);
    TextDrawSetSelectable(TDL_Text[40], false);
    TextDrawSetPreviewModel(TDL_Text[40], 411);
    TextDrawSetPreviewRot(TDL_Text[40], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[40], -1, -1);

    TDL_Text[41] = TextDrawCreate(426.0, 84.50091, "OBJECT");
    if (TDL_Text[41] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[41], 0.3005, 1.9512);
    TextDrawTextSize(TDL_Text[41], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[41], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[41], 0x95B4B5FF);
    TextDrawUseBox(TDL_Text[41], false);
    TextDrawBoxColour(TDL_Text[41], 0x00000080);
    TextDrawSetShadow(TDL_Text[41], 0);
    TextDrawSetOutline(TDL_Text[41], 0);
    TextDrawBackgroundColour(TDL_Text[41], 0x000000FF);
    TextDrawFont(TDL_Text[41], TEXT_DRAW_FONT_2);
    TextDrawSetProportional(TDL_Text[41], true);
    TextDrawSetSelectable(TDL_Text[41], false);
    TextDrawSetPreviewModel(TDL_Text[41], 411);
    TextDrawSetPreviewRot(TDL_Text[41], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[41], -1, -1);

    TDL_Text[42] = TextDrawCreate(611.0, 83.60581, "1274");
    if (TDL_Text[42] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[42], 0.4491, 2.1905);
    TextDrawTextSize(TDL_Text[42], 0.0, 90.0);
    TextDrawAlignment(TDL_Text[42], TEXT_DRAW_ALIGN_RIGHT);
    TextDrawColour(TDL_Text[42], 0xF8B970FF);
    TextDrawUseBox(TDL_Text[42], false);
    TextDrawBoxColour(TDL_Text[42], 0x00000080);
    TextDrawSetShadow(TDL_Text[42], 0);
    TextDrawSetOutline(TDL_Text[42], 0);
    TextDrawBackgroundColour(TDL_Text[42], 0x000000FF);
    TextDrawFont(TDL_Text[42], TEXT_DRAW_FONT_3);
    TextDrawSetProportional(TDL_Text[42], true);
    TextDrawSetSelectable(TDL_Text[42], false);
    TextDrawSetPreviewModel(TDL_Text[42], 411);
    TextDrawSetPreviewRot(TDL_Text[42], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[42], -1, -1);

    TDL_Text[43] = TextDrawCreate(426.0, 119.46667, "LD_BUM:blkdot");
    if (TDL_Text[43] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[43], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[43], 185.0, 230.22222);
    TextDrawAlignment(TDL_Text[43], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[43], 0x102D36FF);
    TextDrawUseBox(TDL_Text[43], false);
    TextDrawBoxColour(TDL_Text[43], 0x00000080);
    TextDrawSetShadow(TDL_Text[43], 0);
    TextDrawSetOutline(TDL_Text[43], 0);
    TextDrawBackgroundColour(TDL_Text[43], 0x000000FF);
    TextDrawFont(TDL_Text[43], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[43], true);
    TextDrawSetSelectable(TDL_Text[43], false);
    TextDrawSetPreviewModel(TDL_Text[43], 411);
    TextDrawSetPreviewRot(TDL_Text[43], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[43], -1, -1);

    TDL_Text[44] = TextDrawCreate(426.0, 119.46667, "LD_BUM:blkdot");
    if (TDL_Text[44] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[44], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[44], 10.5, 1.86667);
    TextDrawAlignment(TDL_Text[44], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[44], 0xF8B970FF);
    TextDrawUseBox(TDL_Text[44], false);
    TextDrawBoxColour(TDL_Text[44], 0x00000080);
    TextDrawSetShadow(TDL_Text[44], 0);
    TextDrawSetOutline(TDL_Text[44], 0);
    TextDrawBackgroundColour(TDL_Text[44], 0x000000FF);
    TextDrawFont(TDL_Text[44], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[44], true);
    TextDrawSetSelectable(TDL_Text[44], false);
    TextDrawSetPreviewModel(TDL_Text[44], 411);
    TextDrawSetPreviewRot(TDL_Text[44], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[44], -1, -1);

    TDL_Text[45] = TextDrawCreate(426.0, 119.46667, "LD_BUM:blkdot");
    if (TDL_Text[45] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[45], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[45], 1.5, 13.06667);
    TextDrawAlignment(TDL_Text[45], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[45], 0xF8B970FF);
    TextDrawUseBox(TDL_Text[45], false);
    TextDrawBoxColour(TDL_Text[45], 0x00000080);
    TextDrawSetShadow(TDL_Text[45], 0);
    TextDrawSetOutline(TDL_Text[45], 0);
    TextDrawBackgroundColour(TDL_Text[45], 0x000000FF);
    TextDrawFont(TDL_Text[45], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[45], true);
    TextDrawSetSelectable(TDL_Text[45], false);
    TextDrawSetPreviewModel(TDL_Text[45], 411);
    TextDrawSetPreviewRot(TDL_Text[45], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[45], -1, -1);

    TDL_Text[46] = TextDrawCreate(426.0, 347.82222, "LD_BUM:blkdot");
    if (TDL_Text[46] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[46], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[46], 10.5, 1.86667);
    TextDrawAlignment(TDL_Text[46], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[46], 0xF8B970FF);
    TextDrawUseBox(TDL_Text[46], false);
    TextDrawBoxColour(TDL_Text[46], 0x00000080);
    TextDrawSetShadow(TDL_Text[46], 0);
    TextDrawSetOutline(TDL_Text[46], 0);
    TextDrawBackgroundColour(TDL_Text[46], 0x000000FF);
    TextDrawFont(TDL_Text[46], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[46], true);
    TextDrawSetSelectable(TDL_Text[46], false);
    TextDrawSetPreviewModel(TDL_Text[46], 411);
    TextDrawSetPreviewRot(TDL_Text[46], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[46], -1, -1);

    TDL_Text[47] = TextDrawCreate(426.0, 336.62222, "LD_BUM:blkdot");
    if (TDL_Text[47] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[47], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[47], 1.5, 13.06667);
    TextDrawAlignment(TDL_Text[47], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[47], 0xF8B970FF);
    TextDrawUseBox(TDL_Text[47], false);
    TextDrawBoxColour(TDL_Text[47], 0x00000080);
    TextDrawSetShadow(TDL_Text[47], 0);
    TextDrawSetOutline(TDL_Text[47], 0);
    TextDrawBackgroundColour(TDL_Text[47], 0x000000FF);
    TextDrawFont(TDL_Text[47], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[47], true);
    TextDrawSetSelectable(TDL_Text[47], false);
    TextDrawSetPreviewModel(TDL_Text[47], 411);
    TextDrawSetPreviewRot(TDL_Text[47], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[47], -1, -1);

    TDL_Text[48] = TextDrawCreate(600.5, 119.46667, "LD_BUM:blkdot");
    if (TDL_Text[48] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[48], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[48], 10.5, 1.86667);
    TextDrawAlignment(TDL_Text[48], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[48], 0xF8B970FF);
    TextDrawUseBox(TDL_Text[48], false);
    TextDrawBoxColour(TDL_Text[48], 0x00000080);
    TextDrawSetShadow(TDL_Text[48], 0);
    TextDrawSetOutline(TDL_Text[48], 0);
    TextDrawBackgroundColour(TDL_Text[48], 0x000000FF);
    TextDrawFont(TDL_Text[48], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[48], true);
    TextDrawSetSelectable(TDL_Text[48], false);
    TextDrawSetPreviewModel(TDL_Text[48], 411);
    TextDrawSetPreviewRot(TDL_Text[48], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[48], -1, -1);

    TDL_Text[49] = TextDrawCreate(609.5, 119.46667, "LD_BUM:blkdot");
    if (TDL_Text[49] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[49], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[49], 1.5, 13.06667);
    TextDrawAlignment(TDL_Text[49], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[49], 0xF8B970FF);
    TextDrawUseBox(TDL_Text[49], false);
    TextDrawBoxColour(TDL_Text[49], 0x00000080);
    TextDrawSetShadow(TDL_Text[49], 0);
    TextDrawSetOutline(TDL_Text[49], 0);
    TextDrawBackgroundColour(TDL_Text[49], 0x000000FF);
    TextDrawFont(TDL_Text[49], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[49], true);
    TextDrawSetSelectable(TDL_Text[49], false);
    TextDrawSetPreviewModel(TDL_Text[49], 411);
    TextDrawSetPreviewRot(TDL_Text[49], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[49], -1, -1);

    TDL_Text[50] = TextDrawCreate(600.5, 347.82222, "LD_BUM:blkdot");
    if (TDL_Text[50] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[50], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[50], 10.5, 1.86667);
    TextDrawAlignment(TDL_Text[50], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[50], 0xF8B970FF);
    TextDrawUseBox(TDL_Text[50], false);
    TextDrawBoxColour(TDL_Text[50], 0x00000080);
    TextDrawSetShadow(TDL_Text[50], 0);
    TextDrawSetOutline(TDL_Text[50], 0);
    TextDrawBackgroundColour(TDL_Text[50], 0x000000FF);
    TextDrawFont(TDL_Text[50], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[50], true);
    TextDrawSetSelectable(TDL_Text[50], false);
    TextDrawSetPreviewModel(TDL_Text[50], 411);
    TextDrawSetPreviewRot(TDL_Text[50], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[50], -1, -1);

    TDL_Text[51] = TextDrawCreate(609.5, 336.62222, "LD_BUM:blkdot");
    if (TDL_Text[51] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[51], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[51], 1.5, 13.06667);
    TextDrawAlignment(TDL_Text[51], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[51], 0xF8B970FF);
    TextDrawUseBox(TDL_Text[51], false);
    TextDrawBoxColour(TDL_Text[51], 0x00000080);
    TextDrawSetShadow(TDL_Text[51], 0);
    TextDrawSetOutline(TDL_Text[51], 0);
    TextDrawBackgroundColour(TDL_Text[51], 0x000000FF);
    TextDrawFont(TDL_Text[51], TEXT_DRAW_FONT_SPRITE_DRAW);
    TextDrawSetProportional(TDL_Text[51], true);
    TextDrawSetSelectable(TDL_Text[51], false);
    TextDrawSetPreviewModel(TDL_Text[51], 411);
    TextDrawSetPreviewRot(TDL_Text[51], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[51], -1, -1);

    TDL_Text[52] = TextDrawCreate(432.0, 126.93333, "Preview");
    if (TDL_Text[52] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[52], 0.45, 1.8);
    TextDrawTextSize(TDL_Text[52], 173.0, 215.28889);
    TextDrawAlignment(TDL_Text[52], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[52], 0xFFFFFFFF);
    TextDrawUseBox(TDL_Text[52], false);
    TextDrawBoxColour(TDL_Text[52], 0x00000080);
    TextDrawSetShadow(TDL_Text[52], 0);
    TextDrawSetOutline(TDL_Text[52], 0);
    TextDrawBackgroundColour(TDL_Text[52], 0x00000000);
    TextDrawFont(TDL_Text[52], TEXT_DRAW_FONT_MODEL_PREVIEW);
    TextDrawSetProportional(TDL_Text[52], true);
    TextDrawSetSelectable(TDL_Text[52], false);
    TextDrawSetPreviewModel(TDL_Text[52], 1274);
    TextDrawSetPreviewRot(TDL_Text[52], -9.0, 0.0, -23.0, 1.1);
    TextDrawSetPreviewVehicleColours(TDL_Text[52], -1, -1);

    TDL_Text[53] = TextDrawCreate(426.0, 363.81312, "DOLLAR");
    if (TDL_Text[53] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[53], 0.6443, 3.1429);
    TextDrawTextSize(TDL_Text[53], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[53], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[53], 0xFFF1D8FF);
    TextDrawUseBox(TDL_Text[53], false);
    TextDrawBoxColour(TDL_Text[53], 0x00000080);
    TextDrawSetShadow(TDL_Text[53], 0);
    TextDrawSetOutline(TDL_Text[53], 0);
    TextDrawBackgroundColour(TDL_Text[53], 0x000000FF);
    TextDrawFont(TDL_Text[53], TEXT_DRAW_FONT_3);
    TextDrawSetProportional(TDL_Text[53], true);
    TextDrawSetSelectable(TDL_Text[53], false);
    TextDrawSetPreviewModel(TDL_Text[53], 411);
    TextDrawSetPreviewRot(TDL_Text[53], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[53], -1, -1);

    TDL_Text[54] = TextDrawCreate(426.0, 402.46379, "ZOOM   1.10");
    if (TDL_Text[54] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[54], 0.2817, 1.8293);
    TextDrawTextSize(TDL_Text[54], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[54], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[54], 0x95B4B5FF);
    TextDrawUseBox(TDL_Text[54], false);
    TextDrawBoxColour(TDL_Text[54], 0x00000080);
    TextDrawSetShadow(TDL_Text[54], 0);
    TextDrawSetOutline(TDL_Text[54], 0);
    TextDrawBackgroundColour(TDL_Text[54], 0x000000FF);
    TextDrawFont(TDL_Text[54], TEXT_DRAW_FONT_2);
    TextDrawSetProportional(TDL_Text[54], true);
    TextDrawSetSelectable(TDL_Text[54], false);
    TextDrawSetPreviewModel(TDL_Text[54], 411);
    TextDrawSetPreviewRot(TDL_Text[54], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[54], -1, -1);

    TDL_Text[55] = TextDrawCreate(611.0, 402.46379, "Z   -23");
    if (TDL_Text[55] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[55], 0.2817, 1.8293);
    TextDrawTextSize(TDL_Text[55], 0.0, 90.0);
    TextDrawAlignment(TDL_Text[55], TEXT_DRAW_ALIGN_RIGHT);
    TextDrawColour(TDL_Text[55], 0xF8B970FF);
    TextDrawUseBox(TDL_Text[55], false);
    TextDrawBoxColour(TDL_Text[55], 0x00000080);
    TextDrawSetShadow(TDL_Text[55], 0);
    TextDrawSetOutline(TDL_Text[55], 0);
    TextDrawBackgroundColour(TDL_Text[55], 0x000000FF);
    TextDrawFont(TDL_Text[55], TEXT_DRAW_FONT_2);
    TextDrawSetProportional(TDL_Text[55], true);
    TextDrawSetSelectable(TDL_Text[55], false);
    TextDrawSetPreviewModel(TDL_Text[55], 411);
    TextDrawSetPreviewRot(TDL_Text[55], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[55], -1, -1);
    return 1;
}

stock TDL_Show(playerid)
{
    if (TDL_Count != 56) return 0;
    TextDrawShowForPlayer(playerid, TDL_Text[0]);
    TextDrawShowForPlayer(playerid, TDL_Text[1]);
    TextDrawShowForPlayer(playerid, TDL_Text[2]);
    TextDrawShowForPlayer(playerid, TDL_Text[3]);
    TextDrawShowForPlayer(playerid, TDL_Text[4]);
    TextDrawShowForPlayer(playerid, TDL_Text[5]);
    TextDrawShowForPlayer(playerid, TDL_Text[6]);
    TextDrawShowForPlayer(playerid, TDL_Text[7]);
    TextDrawShowForPlayer(playerid, TDL_Text[8]);
    TextDrawShowForPlayer(playerid, TDL_Text[9]);
    TextDrawShowForPlayer(playerid, TDL_Text[10]);
    TextDrawShowForPlayer(playerid, TDL_Text[11]);
    TextDrawShowForPlayer(playerid, TDL_Text[12]);
    TextDrawShowForPlayer(playerid, TDL_Text[13]);
    TextDrawShowForPlayer(playerid, TDL_Text[14]);
    TextDrawShowForPlayer(playerid, TDL_Text[15]);
    TextDrawShowForPlayer(playerid, TDL_Text[16]);
    TextDrawShowForPlayer(playerid, TDL_Text[17]);
    TextDrawShowForPlayer(playerid, TDL_Text[18]);
    TextDrawShowForPlayer(playerid, TDL_Text[19]);
    TextDrawShowForPlayer(playerid, TDL_Text[20]);
    TextDrawShowForPlayer(playerid, TDL_Text[21]);
    TextDrawShowForPlayer(playerid, TDL_Text[22]);
    TextDrawShowForPlayer(playerid, TDL_Text[23]);
    TextDrawShowForPlayer(playerid, TDL_Text[24]);
    TextDrawShowForPlayer(playerid, TDL_Text[25]);
    TextDrawShowForPlayer(playerid, TDL_Text[26]);
    TextDrawShowForPlayer(playerid, TDL_Text[27]);
    TextDrawShowForPlayer(playerid, TDL_Text[28]);
    TextDrawShowForPlayer(playerid, TDL_Text[29]);
    TextDrawShowForPlayer(playerid, TDL_Text[30]);
    TextDrawShowForPlayer(playerid, TDL_Text[31]);
    TextDrawShowForPlayer(playerid, TDL_Text[32]);
    TextDrawShowForPlayer(playerid, TDL_Text[33]);
    TextDrawShowForPlayer(playerid, TDL_Text[34]);
    TextDrawShowForPlayer(playerid, TDL_Text[35]);
    TextDrawShowForPlayer(playerid, TDL_Text[36]);
    TextDrawShowForPlayer(playerid, TDL_Text[37]);
    TextDrawShowForPlayer(playerid, TDL_Text[38]);
    TextDrawShowForPlayer(playerid, TDL_Text[39]);
    TextDrawShowForPlayer(playerid, TDL_Text[40]);
    TextDrawShowForPlayer(playerid, TDL_Text[41]);
    TextDrawShowForPlayer(playerid, TDL_Text[42]);
    TextDrawShowForPlayer(playerid, TDL_Text[43]);
    TextDrawShowForPlayer(playerid, TDL_Text[44]);
    TextDrawShowForPlayer(playerid, TDL_Text[45]);
    TextDrawShowForPlayer(playerid, TDL_Text[46]);
    TextDrawShowForPlayer(playerid, TDL_Text[47]);
    TextDrawShowForPlayer(playerid, TDL_Text[48]);
    TextDrawShowForPlayer(playerid, TDL_Text[49]);
    TextDrawShowForPlayer(playerid, TDL_Text[50]);
    TextDrawShowForPlayer(playerid, TDL_Text[51]);
    TextDrawShowForPlayer(playerid, TDL_Text[52]);
    TextDrawShowForPlayer(playerid, TDL_Text[53]);
    TextDrawShowForPlayer(playerid, TDL_Text[54]);
    TextDrawShowForPlayer(playerid, TDL_Text[55]);
    return 1;
}
