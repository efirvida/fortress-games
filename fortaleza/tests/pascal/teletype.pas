{ The paper of the original: what it writes goes to the output, line by line. }
unit TeleType;
interface
uses Objects;
const
  stThinking = 6;
  stWaiting = 5;
  Visible: boolean = true;
type
  PTeleT = ^TeleT;
  TeleT = object(TObject)
    procedure StartTransmition; virtual;
    procedure Sendln(s: string); virtual;
    procedure SetState(st: word); virtual;
    procedure Clear; virtual;
    procedure NewPaper; virtual;
  end;
procedure SetSpeed(s: word);
procedure NormalCursor;
implementation
procedure TeleT.StartTransmition; begin end;
procedure TeleT.Sendln(s: string); begin writeln(s) end;
procedure TeleT.SetState(st: word); begin end;
procedure TeleT.Clear; begin end;
procedure TeleT.NewPaper; begin end;
procedure SetSpeed(s: word); begin end;
procedure NormalCursor; begin end;
end.
