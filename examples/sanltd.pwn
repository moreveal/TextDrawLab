// TextDrawLab | open.mp | #include <open.mp>
// TDL_Create() -> TDL_Show(playerid) -> TDL_Destroy()
new Text:TDL_Text[14];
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

    TDL_Text[0] = TextDrawCreate(26.0, 5.0, "SAN LTD   /   SA-MP    0.3.7");
    if (TDL_Text[0] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[0], 0.35, 1.7);
    TextDrawTextSize(TDL_Text[0], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[0], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[0], 0x75D7C2FF);
    TextDrawUseBox(TDL_Text[0], false);
    TextDrawBoxColour(TDL_Text[0], 0x00000080);
    TextDrawSetShadow(TDL_Text[0], 0);
    TextDrawSetOutline(TDL_Text[0], 0);
    TextDrawBackgroundColour(TDL_Text[0], 0x000000FF);
    TextDrawFont(TDL_Text[0], TEXT_DRAW_FONT_2);
    TextDrawSetProportional(TDL_Text[0], true);
    TextDrawSetSelectable(TDL_Text[0], false);
    TextDrawSetPreviewModel(TDL_Text[0], 411);
    TextDrawSetPreviewRot(TDL_Text[0], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[0], -1, -1);

    TDL_Text[1] = TextDrawCreate(26.0, 36.0, "FONT  00");
    if (TDL_Text[1] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[1], 0.26, 1.3);
    TextDrawTextSize(TDL_Text[1], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[1], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[1], 0xFFB178FF);
    TextDrawUseBox(TDL_Text[1], false);
    TextDrawBoxColour(TDL_Text[1], 0x00000080);
    TextDrawSetShadow(TDL_Text[1], 0);
    TextDrawSetOutline(TDL_Text[1], 0);
    TextDrawBackgroundColour(TDL_Text[1], 0x000000FF);
    TextDrawFont(TDL_Text[1], TEXT_DRAW_FONT_2);
    TextDrawSetProportional(TDL_Text[1], true);
    TextDrawSetSelectable(TDL_Text[1], false);
    TextDrawSetPreviewModel(TDL_Text[1], 411);
    TextDrawSetPreviewRot(TDL_Text[1], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[1], -1, -1);

    TDL_Text[2] = TextDrawCreate(26.0, 52.0, "A\x80;\x8B;\x82;\x83;EE\x84;\x88;\x85;\x86;K\x87;MHO\x8C;PC\x8F;Y\x81;X\x89;\x8D;\x8E;\x8A;\x90;\x91;\x92;\x93;\x94;\x95;");
    if (TDL_Text[2] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[2], 0.525, 2.1);
    TextDrawTextSize(TDL_Text[2], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[2], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[2], 0xFFEDD5FF);
    TextDrawUseBox(TDL_Text[2], false);
    TextDrawBoxColour(TDL_Text[2], 0x00000080);
    TextDrawSetShadow(TDL_Text[2], 0);
    TextDrawSetOutline(TDL_Text[2], 0);
    TextDrawBackgroundColour(TDL_Text[2], 0x000000FF);
    TextDrawFont(TDL_Text[2], TEXT_DRAW_FONT_0);
    TextDrawSetProportional(TDL_Text[2], true);
    TextDrawSetSelectable(TDL_Text[2], false);
    TextDrawSetPreviewModel(TDL_Text[2], 411);
    TextDrawSetPreviewRot(TDL_Text[2], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[2], -1, -1);

    TDL_Text[3] = TextDrawCreate(26.0, 81.0, "a\x97;\xA2;\x99;\x9A;ee\x9B;\x9F;\x9C;\x9D;k\x9E;\xAF;\xAE;o\xA3;pc\xA6;y\x98;x\xA0;\xA4;\xA5;\xA1;\xA7;\xA8;\xA9;\xAA;\xAB;\xAC;");
    if (TDL_Text[3] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[3], 0.54, 2.15);
    TextDrawTextSize(TDL_Text[3], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[3], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[3], 0xE0EAEFFF);
    TextDrawUseBox(TDL_Text[3], false);
    TextDrawBoxColour(TDL_Text[3], 0x00000080);
    TextDrawSetShadow(TDL_Text[3], 0);
    TextDrawSetOutline(TDL_Text[3], 0);
    TextDrawBackgroundColour(TDL_Text[3], 0x000000FF);
    TextDrawFont(TDL_Text[3], TEXT_DRAW_FONT_0);
    TextDrawSetProportional(TDL_Text[3], true);
    TextDrawSetSelectable(TDL_Text[3], false);
    TextDrawSetPreviewModel(TDL_Text[3], 411);
    TextDrawSetPreviewRot(TDL_Text[3], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[3], -1, -1);

    TDL_Text[4] = TextDrawCreate(26.0, 131.0, "FONT  01");
    if (TDL_Text[4] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[4], 0.26, 1.3);
    TextDrawTextSize(TDL_Text[4], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[4], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[4], 0xFFB178FF);
    TextDrawUseBox(TDL_Text[4], false);
    TextDrawBoxColour(TDL_Text[4], 0x00000080);
    TextDrawSetShadow(TDL_Text[4], 0);
    TextDrawSetOutline(TDL_Text[4], 0);
    TextDrawBackgroundColour(TDL_Text[4], 0x000000FF);
    TextDrawFont(TDL_Text[4], TEXT_DRAW_FONT_2);
    TextDrawSetProportional(TDL_Text[4], true);
    TextDrawSetSelectable(TDL_Text[4], false);
    TextDrawSetPreviewModel(TDL_Text[4], 411);
    TextDrawSetPreviewRot(TDL_Text[4], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[4], -1, -1);

    TDL_Text[5] = TextDrawCreate(26.0, 147.0, "A\x80;\x8B;\x82;\x83;EE\x84;\x88;\x85;\x86;K\x87;MHO\x8C;PC\x8F;Y\x81;X\x89;\x8D;\x8E;\x8A;\x90;\x91;\x92;\x93;\x94;\x95;");
    if (TDL_Text[5] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[5], 0.525, 2.1);
    TextDrawTextSize(TDL_Text[5], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[5], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[5], 0xFFEDD5FF);
    TextDrawUseBox(TDL_Text[5], false);
    TextDrawBoxColour(TDL_Text[5], 0x00000080);
    TextDrawSetShadow(TDL_Text[5], 0);
    TextDrawSetOutline(TDL_Text[5], 0);
    TextDrawBackgroundColour(TDL_Text[5], 0x000000FF);
    TextDrawFont(TDL_Text[5], TEXT_DRAW_FONT_1);
    TextDrawSetProportional(TDL_Text[5], true);
    TextDrawSetSelectable(TDL_Text[5], false);
    TextDrawSetPreviewModel(TDL_Text[5], 411);
    TextDrawSetPreviewRot(TDL_Text[5], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[5], -1, -1);

    TDL_Text[6] = TextDrawCreate(26.0, 176.0, "a\x97;\xA2;\x99;\x9A;ee\x9B;\x9F;\x9C;\x9D;k\x9E;\xAF;\xAE;o\xA3;pc\xA6;y\x98;x\xA0;\xA4;\xA5;\xA1;\xA7;\xA8;\xA9;\xAA;\xAB;\xAC;");
    if (TDL_Text[6] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[6], 0.54, 2.15);
    TextDrawTextSize(TDL_Text[6], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[6], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[6], 0xE0EAEFFF);
    TextDrawUseBox(TDL_Text[6], false);
    TextDrawBoxColour(TDL_Text[6], 0x00000080);
    TextDrawSetShadow(TDL_Text[6], 0);
    TextDrawSetOutline(TDL_Text[6], 0);
    TextDrawBackgroundColour(TDL_Text[6], 0x000000FF);
    TextDrawFont(TDL_Text[6], TEXT_DRAW_FONT_1);
    TextDrawSetProportional(TDL_Text[6], true);
    TextDrawSetSelectable(TDL_Text[6], false);
    TextDrawSetPreviewModel(TDL_Text[6], 411);
    TextDrawSetPreviewRot(TDL_Text[6], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[6], -1, -1);

    TDL_Text[7] = TextDrawCreate(26.0, 226.0, "FONT  02");
    if (TDL_Text[7] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[7], 0.26, 1.3);
    TextDrawTextSize(TDL_Text[7], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[7], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[7], 0xFFB178FF);
    TextDrawUseBox(TDL_Text[7], false);
    TextDrawBoxColour(TDL_Text[7], 0x00000080);
    TextDrawSetShadow(TDL_Text[7], 0);
    TextDrawSetOutline(TDL_Text[7], 0);
    TextDrawBackgroundColour(TDL_Text[7], 0x000000FF);
    TextDrawFont(TDL_Text[7], TEXT_DRAW_FONT_2);
    TextDrawSetProportional(TDL_Text[7], true);
    TextDrawSetSelectable(TDL_Text[7], false);
    TextDrawSetPreviewModel(TDL_Text[7], 411);
    TextDrawSetPreviewRot(TDL_Text[7], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[7], -1, -1);

    TDL_Text[8] = TextDrawCreate(26.0, 242.0, "A\x80;\x8B;\x82;\x83;EE\x84;\x88;\x85;\x86;K\x87;MHO\x8C;PC\x8F;Y\x81;X\x89;\x8D;\x8E;\x8A;\x90;\x91;\x92;\x93;\x94;\x95;");
    if (TDL_Text[8] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[8], 0.525, 2.1);
    TextDrawTextSize(TDL_Text[8], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[8], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[8], 0xFFEDD5FF);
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

    TDL_Text[9] = TextDrawCreate(26.0, 271.0, "a\x97;\xA2;\x99;\x9A;ee\x9B;\x9F;\x9C;\x9D;k\x9E;\xAF;\xAE;o\xA3;pc\xA6;y\x98;x\xA0;\xA4;\xA5;\xA1;\xA7;\xA8;\xA9;\xAA;\xAB;\xAC;");
    if (TDL_Text[9] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[9], 0.54, 2.15);
    TextDrawTextSize(TDL_Text[9], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[9], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[9], 0xE0EAEFFF);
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

    TDL_Text[10] = TextDrawCreate(26.0, 321.0, "FONT  03");
    if (TDL_Text[10] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[10], 0.26, 1.3);
    TextDrawTextSize(TDL_Text[10], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[10], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[10], 0xFFB178FF);
    TextDrawUseBox(TDL_Text[10], false);
    TextDrawBoxColour(TDL_Text[10], 0x00000080);
    TextDrawSetShadow(TDL_Text[10], 0);
    TextDrawSetOutline(TDL_Text[10], 0);
    TextDrawBackgroundColour(TDL_Text[10], 0x000000FF);
    TextDrawFont(TDL_Text[10], TEXT_DRAW_FONT_2);
    TextDrawSetProportional(TDL_Text[10], true);
    TextDrawSetSelectable(TDL_Text[10], false);
    TextDrawSetPreviewModel(TDL_Text[10], 411);
    TextDrawSetPreviewRot(TDL_Text[10], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[10], -1, -1);

    TDL_Text[11] = TextDrawCreate(26.0, 337.0, "A\x80;\x8B;\x82;\x83;EE\x84;\x88;\x85;\x86;K\x87;MHO\x8C;PC\x8F;Y\x81;X\x89;\x8D;\x8E;\x8A;\x90;\x91;\x92;\x93;\x94;\x95;");
    if (TDL_Text[11] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[11], 0.525, 2.1);
    TextDrawTextSize(TDL_Text[11], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[11], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[11], 0xFFEDD5FF);
    TextDrawUseBox(TDL_Text[11], false);
    TextDrawBoxColour(TDL_Text[11], 0x00000080);
    TextDrawSetShadow(TDL_Text[11], 0);
    TextDrawSetOutline(TDL_Text[11], 0);
    TextDrawBackgroundColour(TDL_Text[11], 0x000000FF);
    TextDrawFont(TDL_Text[11], TEXT_DRAW_FONT_3);
    TextDrawSetProportional(TDL_Text[11], true);
    TextDrawSetSelectable(TDL_Text[11], false);
    TextDrawSetPreviewModel(TDL_Text[11], 411);
    TextDrawSetPreviewRot(TDL_Text[11], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[11], -1, -1);

    TDL_Text[12] = TextDrawCreate(26.0, 366.0, "a\x97;\xA2;\x99;\x9A;ee\x9B;\x9F;\x9C;\x9D;k\x9E;\xAF;\xAE;o\xA3;pc\xA6;y\x98;x\xA0;\xA4;\xA5;\xA1;\xA7;\xA8;\xA9;\xAA;\xAB;\xAC;");
    if (TDL_Text[12] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[12], 0.54, 2.15);
    TextDrawTextSize(TDL_Text[12], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[12], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[12], 0xE0EAEFFF);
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

    TDL_Text[13] = TextDrawCreate(26.0, 415.0, "~y~\x81;o\xAE;ap\xA9; ~w~\x8E;e\x98;po\x9E;\x9E;   /   \x8A;yka   /   \x8D;a\x9D;   /   5050   /   E\x9B;\x9C;k   /   \x86;o\x9A;");
    if (TDL_Text[13] == INVALID_TEXT_DRAW) { TDL_Destroy(); return 0; }
    ++TDL_Count;
    TextDrawLetterSize(TDL_Text[13], 0.35, 1.7);
    TextDrawTextSize(TDL_Text[13], 640.0, 90.0);
    TextDrawAlignment(TDL_Text[13], TEXT_DRAW_ALIGN_LEFT);
    TextDrawColour(TDL_Text[13], 0xFFFFFFFF);
    TextDrawUseBox(TDL_Text[13], false);
    TextDrawBoxColour(TDL_Text[13], 0x00000080);
    TextDrawSetShadow(TDL_Text[13], 0);
    TextDrawSetOutline(TDL_Text[13], 0);
    TextDrawBackgroundColour(TDL_Text[13], 0x000000FF);
    TextDrawFont(TDL_Text[13], TEXT_DRAW_FONT_1);
    TextDrawSetProportional(TDL_Text[13], true);
    TextDrawSetSelectable(TDL_Text[13], false);
    TextDrawSetPreviewModel(TDL_Text[13], 411);
    TextDrawSetPreviewRot(TDL_Text[13], 0.0, 0.0, 0.0, 1.0);
    TextDrawSetPreviewVehicleColours(TDL_Text[13], -1, -1);
    return 1;
}

stock TDL_Show(playerid)
{
    if (TDL_Count != 14) return 0;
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
    return 1;
}
